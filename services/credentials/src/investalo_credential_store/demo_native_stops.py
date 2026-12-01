"""Durable own-position broker SL mirror and GET-only native execution recovery."""
from dataclasses import replace
from decimal import Decimal, ROUND_CEILING
from datetime import timedelta
import hashlib
import hmac
import json
import os
import time

from investalo_bitget import parse
from investalo_bitget.futures_demo import DemoRejected
from investalo_bitget.futures_demo_basket import BasketFundingIntent
from investalo_bitget.futures_demo_margin import margin_snapshot, parse_bill_page, MAX_PAGES, MONEY_TOLERANCE
from investalo_bitget.futures_demo_reconcile import native_id
from investalo_trading.futures_broker_stop import BrokerStopFill, check_stop_baseline
from investalo_trading.futures_broker_margin import BrokerMarginBaseline
from investalo_trading.futures_broker_funding import BrokerFundingBill
from investalo_trading.snapshot import primitive, _decode
from investalo_trading.capital_digest import digest
from investalo_trading.models import precise
from .demo_basket_orders import milliseconds
from .demo_stop_transport import SignedStopRequest, HTTPSStopTransport

D=Decimal
SCHEMA="investalo-demo-native-stops/1"


class NativeStops:
    def __init__(self, journal, key, path, write, *, transport=None, now=lambda:time.time_ns()//1000000):
        self.journal,self.key,self.path,self.write=journal,key,path,write
        self.transport,self.now=transport or HTTPSStopTransport(),now
        self.items={}
        self.scope=str(journal._header["journal_id"])
        if path.exists():
            info=path.lstat()
            if not path.is_file() or path.is_symlink() or info.st_uid!=os.getuid() or info.st_nlink!=1 or info.st_mode&0o7777!=0o600 or info.st_size>131072:
                raise DemoRejected("native_stop_state_unconfirmed")
            wire=json.loads(path.read_bytes())
            if not hmac.compare_digest(wire["mac"],self._mac(wire["payload"])):
                raise DemoRejected("native_stop_state_unconfirmed")
            value=json.loads(wire["payload"])
            if value["schema"]!=SCHEMA or value["journal_id"]!=self.scope:
                raise DemoRejected("native_stop_state_scope_changed")
            self.items=value["items"]
        self.last_start=None

    def _mac(self, payload):
        return hmac.new(self.key,(SCHEMA+"\0"+payload).encode(),hashlib.sha256).hexdigest()

    def save(self):
        value=dict(schema=SCHEMA,journal_id=self.scope,items=self.items)
        payload=json.dumps(value,sort_keys=True,separators=(",",":"))
        raw=json.dumps(dict(payload=payload,mac=self._mac(payload))).encode()
        if len(raw)>131072:
            raise DemoRejected("native_stop_state_bound_exceeded")
        self.write(self.path,raw)

    def handles(self, symbol):
        row=self.items.get(symbol)
        return bool(row and row["state"] in ("active","pending","executing"))

    def public(self):
        return {s:dict(cycle=r["cycle"],quantity=r["quantity"],price=r.get("confirmed") if r["state"]!="closed" else None,
            state=("confirmed" if r["state"]=="active" and 0<=self.now()-r.get("confirmed_ms",0)<30000 else
            "pending" if r["state"]!="closed" else "inactive")) for s,r in self.items.items()}

    def _call(self, ports, operation, row, **terms):
        if self.last_start is not None:
            time.sleep(max(0,.11-(time.monotonic()-self.last_start)))
        ports.guard()
        binding=ports.provider._spec.binding
        lease=ports.provider(binding,ports.owner)
        packet=SignedStopRequest(lease,operation,row["symbol"],row["client"],self.now(),**terms)
        self.last_start=time.monotonic()
        response=self.transport(packet)
        ports.guard()
        current=ports.provider(binding,ports.owner)
        if current.spec.record()!=lease.spec.record():
            raise DemoRejected("native_stop_credential_changed")
        raw,at=parse.envelope(response)
        self.last_response_ms=milliseconds(at)
        if not 0<=self.now()-milliseconds(at)<=5000:
            raise DemoRejected("native_stop_source_stale")
        return raw

    def _pages(self, ports, operation, row):
        result=[];cursor=None;seen=set()
        for _ in range(10):
            raw=self._call(ports,operation,row,cursor=cursor)
            if type(raw) is not dict or set(raw)!={"entrustedList","endId"}:
                raise DemoRejected("native_stop_pages_unconfirmed")
            rows,end=raw["entrustedList"],raw["endId"]
            if rows is None and end is None: return result
            if type(rows) is not list or len(rows)>100:
                raise DemoRejected("native_stop_pages_unconfirmed")
            if not rows:
                if end not in ("",None): raise DemoRejected("native_stop_cursor_unconfirmed")
                return result
            for r in rows:
                oid=native_id(r.get("orderId"))
                if oid in seen or cursor is not None and int(oid)>=int(cursor):
                    raise DemoRejected("native_stop_cursor_regressed")
                seen.add(oid);result.append(r)
            cursor=native_id(end)
            if int(cursor)!=min(int(r["orderId"]) for r in rows):
                raise DemoRejected("native_stop_cursor_unconfirmed")
        raise DemoRejected("native_stop_scope_incomplete")

    def accepts(self, raw):
        """Only exact registered own position-loss plans may pass admission."""
        if type(raw) is not dict: return False
        r=self.items.get(str(raw.get("symbol","")).upper())
        if r is None or r["state"] not in ("active","pending"): return False
        try:
            price=parse.amount(raw.get("triggerPrice"))
            return (raw.get("clientOid")==r["client"] and raw.get("planType")=="pos_loss"
                and (not r.get("order_id") or native_id(raw.get("orderId"))==r["order_id"]
                     or r["state"]=="pending" and price is not None and price>=D(r["desired"]))
                and str(raw.get("marginCoin","")).upper()=="USDT"
                and raw.get("posMode")=="one_way_mode" and raw.get("marginMode")=="isolated"
                and raw.get("side")=="sell" and raw.get("posSide") in ("long","net")
                and raw.get("planStatus")=="not_trigger" and raw.get("triggerType")=="fill_price"
                and raw.get("executePrice") in ("","0",None)
                and price is not None and price>=D(r.get("confirmed") or r["desired"]))
        except Exception:
            return False

    def _scope(self, ports, row):
        return BasketFundingIntent(ports.provider._spec.binding,
            __import__("uuid").UUID(self.scope),row["scope_digest"],max(row["armed_ms"],self.now()-29*86400000),self.now())

    def _snapshot(self, ports, row):
        intent=self._scope(ports,row)
        lease=ports.provider(intent.binding,ports.owner)
        reader=ports.dispatcher.margin_source
        wallet=reader._get(lease,intent,"wallet",ports.guard)
        positions=reader._get(lease,intent,"positions",ports.guard)
        snapshot=margin_snapshot(wallet,positions,intent,context=ports.owner,now_ms=self.now(),policy=reader.policy)
        return snapshot,intent,lease

    @precise
    def _executed(self, ports, row, history):
        owned=self.journal.state.book.signal.economic.ledger
        b=next(b for b in owned.baskets if b.symbol==row["symbol"])
        if history.get("planStatus")!="executed" or history.get("clientOid")!=row["client"]:
            raise DemoRejected("native_stop_execution_unconfirmed")
        if (str(history.get("symbol","")).upper()!=row["symbol"] or history.get("planType")!="pos_loss"
                or history.get("triggerType")!="fill_price"
                or parse.amount(history.get("triggerPrice")) not in (
                    D(row["confirmed"]) if row.get("confirmed") else None,D(row["desired"]))):
            raise DemoRejected("native_stop_history_terms_unconfirmed")
        oid=native_id(history.get("executeOrderId"))
        raw=self._call(ports,"detail",row,order_id=oid)
        order_observed_at=parse.EPOCH+timedelta(milliseconds=self.last_response_ms)
        if type(raw) is dict:
            raw=dict(raw)
            for field in ("symbol","marginCoin","reduceOnly"):
                if type(raw.get(field)) is str: raw[field]=raw[field].upper()
        expected=dict(symbol=row["symbol"],side="sell",orderType="market",marginCoin="USDT",
            marginMode="isolated",posMode="one_way_mode",reduceOnly="YES",state="filled")
        if (type(raw) is not dict or any(raw.get(k)!=v for k,v in expected.items())
                or native_id(raw.get("orderId"))!=oid or parse.amount(raw.get("size"))!=b.quantity
                or parse.amount(raw.get("baseVolume"))!=b.quantity or parse.amount(raw.get("leverage"))!=2):
            raise DemoRejected("native_stop_child_terms_unconfirmed")
        baseline=_decode(BrokerMarginBaseline,row["baseline"])
        check_stop_baseline(baseline,owned)
        updated=parse.timestamp_ms(raw.get("uTime"));created=parse.timestamp_ms(raw.get("cTime"))
        if not baseline.observed_ms<=created<=updated<=self.now():
            raise DemoRejected("native_stop_execution_clock_unconfirmed")
        snapshot,intent,lease=self._snapshot(ports,row)
        # Normalize only read-scope IDs for the pure financial reducer; raw
        # native snapshot source digests remain unchanged and in the receipt.
        if (baseline.intent_digest!=snapshot.intent_digest):
            snapshot=replace(snapshot,intent_digest=baseline.intent_digest)
        intent=replace(intent,from_ms=baseline.start_ms)
        reader=ports.dispatcher.margin_source
        pages=[];cursor=None;ids=set()
        for _ in range(MAX_PAGES):
            page=reader._get(lease,intent,"bills",ports.guard,start_ms=baseline.start_ms,
                end_ms=snapshot.observed_ms,cursor=cursor)
            rows,cursor,_=parse_bill_page(page,intent,context=ports.owner,now_ms=self.now(),
                start_ms=baseline.start_ms,end_ms=snapshot.observed_ms,cursor=cursor)
            for item in rows:
                if item["id"] in ids: raise DemoRejected("native_stop_duplicate_bill")
                ids.add(item["id"]);pages.append(item)
            if cursor is None: break
        if cursor is not None: raise DemoRejected("native_stop_bills_incomplete")
        fees=parse.amount(raw.get("fee"),signed=True)
        average=parse.amount(raw.get("priceAvg"))
        if fees is None or fees>0 or average is None or average<=0:
            raise DemoRejected("native_stop_costs_unconfirmed")
        funding=[];close=[]
        for bill in pages:
            if bill["created_ms"]<=baseline.observed_ms: continue
            if bill["coupon_fee"] not in (None,D(0)):
                raise DemoRejected("native_stop_coupon_unconfirmed")
            if bill["kind"]=="contract_settle_fee":
                old=next((p for p in owned.baskets if p.symbol==bill["symbol"] and p.quantity),None)
                if old is None or bill["fee"]!=0: raise DemoRejected("native_stop_funding_unconfirmed")
                funding.append(BrokerFundingBill(digest(("bitget-demo-funding-bill/1",intent.binding.record(),bill["id"])),
                    old.symbol,old.cycle,old.quantity,
                    bill["amount"],parse.EPOCH+timedelta(milliseconds=bill["created_ms"])))
            elif bill["kind"]=="sell" and bill["symbol"]==row["symbol"] and bill["fee"]<=0:
                close.append(bill)
            else:
                raise DemoRejected("native_stop_foreign_cash_activity")
        if (not close or abs(sum((r["fee"] for r in close),D(0))-fees)>MONEY_TOLERANCE
                or abs(sum((r["amount"] for r in close),D(0))-b.quantity*(average-b.average_entry))>MONEY_TOLERANCE):
            raise DemoRejected("native_stop_close_bills_disagree")
        at=parse.EPOCH+timedelta(milliseconds=self.now())
        fill=BrokerStopFill(b.symbol,b.cycle,row["scope_digest"],digest(oid),D(row["confirmed"] or row["desired"]),
            b.quantity,average,fees,baseline,snapshot,
            tuple(sorted(funding,key=lambda b:(b.settled_at,b.symbol,b.id_digest))),updated,order_observed_at,at,
            digest((history,raw,baseline,snapshot,tuple(tuple(sorted(p.items())) for p in pages))))
        ports.guard()
        row["execution_digest"]=fill.native_order_digest;self.save()
        self.journal.append("native_stop_exit",fill=fill,expected_revision=self.journal.state.revision,at=at)
        row["state"]="closed";self.save()

    def sync(self, ports, *, observe_only=False, market=None):
        book=self.journal.state.book
        if book.pending is not None: return
        for s,b,grid in zip(book.signal.signals,book.signal.economic.ledger.baskets,
                            book.signal.profile.plan.grid_rules,strict=True):
            row=self.items.get(b.symbol)
            if row and row["state"]=="new" and (row["cycle"]!=b.cycle or not b.quantity):
                row["state"]="closed";self.save()
            if row and row["state"] in ("active","pending","executing"):
                if row.get("execution_digest") and "native-stop-"+row["execution_digest"] in book.commands:
                    row["state"]="closed";self.save();continue
                if (row["cycle"],D(row["quantity"]))!=(b.cycle,b.quantity):
                    raise DemoRejected("native_stop_owned_cycle_changed")
                plans=self._pages(ports,"pending",row)
                ours=[p for p in plans if p.get("clientOid")==row["client"]]
                if any(not self.accepts(p) for p in plans):
                    raise DemoRejected("native_stop_foreign_plan")
                if len(ours)>1: raise DemoRejected("native_stop_duplicate_plan")
                if ours:
                    p=ours[0];price=parse.amount(p["triggerPrice"])
                    row["order_id"]=native_id(p["orderId"])
                    row["confirmed"]=format(price,"f")
                    row["confirmed_ms"]=self.now()
                    if price>=D(row["desired"]):
                        row["state"]="active"
                else:
                    history=self._pages(ports,"history",row)
                    own=[p for p in history if p.get("clientOid")==row["client"]
                         and (not row.get("order_id") or p.get("orderId")==row["order_id"])]
                    if len(own)==1 and own[0].get("planStatus")=="executed":
                        row["state"]="executing";self.save()
                        self._executed(ports,row,own[0]);return
                    raise DemoRejected("native_stop_pending_unconfirmed")
                self.save()
            if observe_only: continue
            if not b.quantity or not s.protected or s.stop is None: continue
            if s.exit_reasons and not self.handles(b.symbol):
                continue  # Honor already latched exits via the existing host path.
            price=(s.stop/grid.price_tick).to_integral_value(rounding=ROUND_CEILING)*grid.price_tick
            current=(next(p.price for p in market.trade if p.symbol==b.symbol) if market is not None else
                book.signal.trade_prices[book.signal.profile.plan.symbols.index(b.symbol)].price)
            if price>=current:
                continue  # Never install an already crossed trigger; local fallback if no plan exists.
            if row is None or row["state"]=="closed":
                client="ivs"+digest((self.scope,b.symbol,b.cycle))[:29]
                row=dict(symbol=b.symbol,cycle=b.cycle,quantity=format(b.quantity,"f"),client=client,
                    scope_digest=digest((self.scope,b.symbol,b.cycle,"native-stop")),armed_ms=self.now(),
                    confirmed=None,order_id=None,state="new",desired=format(price,"f"))
                self.items[b.symbol]=row
            snapshot,intent,lease=self._snapshot(ports,row)
            check_stop_baseline(snapshot,self.journal.state.book.signal.economic.ledger)
            # Store the actual native before-image, including its source binding.
            row["baseline"]=primitive(snapshot);self.save()
            if row["state"]=="active" and D(row["confirmed"])>=price: continue
            if row["state"]=="pending": raise DemoRejected("native_stop_update_unconfirmed")
            ports.native.pending_empty()
            ports.dispatcher._identity(lease,intent,ports.owner)
            ports.guard()
            if self.now()-snapshot.start_ms>5000:
                raise DemoRejected("native_stop_admission_stale")
            row["desired"]=format(price,"f");row["state"]="pending";self.save()  # unknown before POST
            # No retry, including after a transport timeout. Only GET confirms it.
            self._call(ports,"modify" if row["order_id"] else "place",row,
                trigger=price,**({"order_id":row["order_id"]} if row["order_id"] else {}))
            self.sync(ports,observe_only=True)
            return
