"""Real own journal/AEAD/HTTP packets; synthetic native stop and cash sources."""
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
import json
import unittest
from urllib.parse import urlsplit, parse_qs
from uuid import UUID

import test_demo_h1_worker as fixture
from test_demo_worker_authorization import KEY
from test_futures_demo import response
from investalo_credential_store.demo_native_stops import NativeStops
from investalo_credential_store.demo_h1_runtime import atomic
from investalo_credential_store.demo_stop_transport import stop_request
from investalo_trading.futures_broker_journal import BrokerEntryJournal, _profile
from investalo_credential_store.demo_h1_native import DemoH1NativeGuard
from investalo_credential_store.demo_basket_orders import SignedBasketRequest
from investalo_bitget.futures_demo_basket import BasketFundingIntent, BasketExitIntent, BasketMarketGrid

D=fixture.D


class NativeStopTests(unittest.TestCase):
    def setUp(self):
        self.c=fixture.H1WorkerTests();self.c.setUp()
        self.c.test_no_historical_buy_then_real_stage_margin_times2_and_native_fill()
        self.c.quote=D(65000);self.c.worker.run_once(self.c.ports)
        self.path=Path(self.c.f.temp.name)/"native-stops.json"
        self.posts=[];self.plan=None;self.executed=False;self.lost=False
        self.manager=NativeStops(self.c.f.journal,KEY,self.path,atomic,transport=self.transport,now=lambda:self.c.f.now)
        self.c.ports.provider=self.c.f.provider
        self.c.ports.native=SimpleNamespace(pending_empty=lambda:None)

    def tearDown(self):
        self.c.tearDown()

    def transport(self, packet):
        packet.consume();self.c.f.now+=1
        if packet.method=="POST":
            data=json.loads(packet.body);self.posts.append((packet.target,data))
            self.plan=dict(symbol="BTCUSDT",orderId="456",clientOid=data["clientOid"],
                planType="pos_loss",triggerPrice=data["triggerPrice"],triggerType="fill_price",
                executePrice="0",side="sell",posSide="long",posMode="one_way_mode",
                marginMode="isolated",marginCoin="USDT",planStatus="not_trigger")
            if self.lost: raise TimeoutError("synthetic lost ACK")
            return response(dict(orderId="456",clientOid=data["clientOid"]),at=self.c.f.now)
        query=parse_qs(urlsplit(packet.url).query)
        if "/detail?" in packet.target:
            return response(dict(symbol="BTCUSDT",orderId="789",side="sell",orderType="market",
                marginCoin="USDT",marginMode="isolated",posMode="one_way_mode",reduceOnly="YES",
                leverage="2",state="filled",size=str(self.closed_qty),baseVolume=str(self.closed_qty),
                priceAvg="62000",fee=str(-self.close_fee),cTime=str(self.closed_at),uTime=str(self.closed_at)),
                at=self.c.f.now)
        if "idLessThan" in query: rows=[]
        elif "history?" in packet.target:
            rows=[dict(self.plan,planStatus="executed",executeOrderId="789")] if self.executed else []
        else: rows=[] if self.executed or self.plan is None else [self.plan]
        return response(dict(entrustedList=rows,endId=rows[-1]["orderId"] if rows else None),at=self.c.f.now)

    def arm(self):
        self.manager.sync(self.c.ports)
        self.assertEqual(len(self.posts),1)
        self.assertEqual(self.manager.public()["BTCUSDT"]["state"],"confirmed")

    def test_position_stop_is_native_full_long_market_and_verified_by_get(self):
        self.arm()
        path,data=self.posts[0]
        self.assertTrue(path.endswith("place-tpsl-order"))
        self.assertEqual((data["planType"],data["holdSide"],data["triggerType"],data["executePrice"]),
            ("pos_loss","buy","fill_price","0"))
        self.assertNotIn("size",data)
        self.assertTrue(self.manager.accepts(self.plan))
        self.assertFalse(self.manager.accepts(dict(self.plan,clientOid="foreign")))
        self.assertFalse(self.manager.accepts(dict(self.plan,triggerPrice="1")))
        self.manager.sync(self.c.ports)
        self.assertEqual(len(self.posts),1)

    def test_lost_ack_restart_only_gets_never_repeats_post_and_retains_stop(self):
        self.lost=True
        with self.assertRaises(TimeoutError):self.manager.sync(self.c.ports)
        self.assertEqual(self.manager.items["BTCUSDT"]["state"],"pending")
        manager=NativeStops(self.c.f.journal,KEY,self.path,atomic,transport=self.transport,now=lambda:self.c.f.now)
        manager.sync(self.c.ports)
        self.assertEqual(len(self.posts),1)
        self.assertEqual(manager.public()["BTCUSDT"]["state"],"confirmed")

    def test_modify_keeps_plan_and_never_cancels_or_weakens_stronger_native_stop(self):
        self.arm()
        book=self.c.f.journal.state.book
        signals=tuple(replace(s,stop=s.stop+D(100)) if s.symbol=="BTCUSDT" else s for s in book.signal.signals)
        state=replace(self.c.f.journal.state,book=replace(book,signal=replace(book.signal,signals=signals)))
        self.manager.journal=SimpleNamespace(state=state)
        self.manager.sync(self.c.ports)
        self.assertTrue(self.posts[-1][0].endswith("modify-tpsl-order"))
        self.assertEqual(self.posts[-1][1]["size"],"")
        self.assertEqual(self.posts[-1][1]["orderId"],"456")
        self.plan["triggerPrice"]=str(D(self.plan["triggerPrice"])+D(10))
        self.manager.sync(self.c.ports)
        self.assertEqual(len(self.posts),2)

    def execute_native(self):
        self.arm()
        self.closed_qty=self.c.native_quantity
        self.close_fee=self.closed_qty*D(62000)*D(".0006")
        self.c.f.now+=10;self.closed_at=self.c.f.now
        self.c.native_pnl=self.closed_qty*(D(62000)-self.c.native_average)
        self.c.native_fees+=self.close_fee;self.c.native_quantity=D(0);self.c.native_margin=D(0)
        self.c.trades.append(dict(billId="9999",symbol="BTCUSDT",businessType="sell",coin="USDT",
            amount=str(self.c.native_pnl),fee=str(-self.close_fee),feeByCoupon="0",cTime=str(self.closed_at)))
        self.executed=True;self.c.f.now+=1

    def test_native_full_execution_books_actual_fee_margin_profit_once_and_restores(self):
        self.execute_native()
        self.manager.sync(self.c.ports,observe_only=True)
        state=self.c.f.journal.state
        self.assertEqual(state.book.signal.economic.ledger.baskets[1].quantity,0)
        self.assertIsNone(state.current_attempt)
        self.assertEqual(len(self.c.posts),1)  # Only original opening, no host sale.
        self.assertEqual(len(self.posts),1)    # Only SL placement.
        receipt=self.c.f.journal.receipt
        jid=UUID(self.c.f.journal._header["journal_id"])
        original_digest=_profile(self.c.f.journal._header["profile"]).profile_digest
        self.c.f.journal.close()
        self.c.f.journal=BrokerEntryJournal.restore(self.c.f.path,journal_id=jid,
            profile_digest=original_digest,
            minimum_receipt=receipt)
        self.assertEqual(self.c.f.journal.state,state)

    def test_missing_native_fee_evidence_stays_pending_and_never_creates_host_sale(self):
        self.execute_native()
        self.c.trades[-1]["fee"]="0"
        before=self.c.f.journal.receipt
        with self.assertRaises(Exception):self.manager.sync(self.c.ports,observe_only=True)
        self.assertEqual(self.c.f.journal.receipt,before)
        self.assertEqual(len(self.c.posts),1)
        self.assertEqual(self.manager.public()["BTCUSDT"]["state"],"pending")

    def test_financial_commit_survives_missing_stop_state_ack_without_duplicate_exit(self):
        self.execute_native()
        def fail_close(path,raw):
            value=json.loads(json.loads(raw)["payload"])
            if value["items"]["BTCUSDT"]["state"]=="closed":
                raise OSError("synthetic lost registry ACK")
            atomic(path,raw)
        self.manager.write=fail_close
        with self.assertRaises(OSError):self.manager.sync(self.c.ports,observe_only=True)
        receipt=self.c.f.journal.receipt
        self.assertEqual(self.c.f.journal.state.book.signal.economic.ledger.baskets[1].quantity,0)
        restored=NativeStops(self.c.f.journal,KEY,self.path,atomic,transport=self.transport,now=lambda:self.c.f.now)
        restored.sync(self.c.ports,observe_only=True)
        self.assertEqual(self.c.f.journal.receipt,receipt)
        self.assertEqual(restored.items["BTCUSDT"]["state"],"closed")

    def test_native_close_with_concurrent_funding_uses_atomic_existing_financial_reducer(self):
        self.execute_native()
        close_pnl=self.c.native_pnl
        self.c.native_pnl+=D(1)
        self.c.trades.append(dict(billId="9998",symbol="BTCUSDT",businessType="contract_settle_fee",coin="USDT",
            amount="1",fee="0",feeByCoupon="0",cTime=str(self.closed_at-1)))
        self.manager.sync(self.c.ports,observe_only=True)
        ledger=self.c.f.journal.state.book.signal.economic.ledger
        self.assertEqual(ledger.closed_baskets,1)
        self.assertEqual(ledger.realized_net_pnl,close_pnl+D(1)-self.c.native_fees)
        self.assertIn(fixture.digest(("bitget-demo-funding-bill/1",fixture.BINDING.record(),"9998")),
            self.c.f.journal.state.funding_ids)

    def test_foreign_scope_and_unsupported_stop_orders_have_no_request(self):
        for op in ("cancel_all","place_order","live"):
            with self.assertRaises(Exception):stop_request(op,"BTCUSDT","ivs"+"a"*29)
        with self.assertRaises(Exception):stop_request("place","BTCUSDT","foreign",trigger=D(1))

    def test_complete_native_admission_reuses_only_original_live_cohort_and_never_revoked_actor(self):
        calls=[]
        scope=BasketFundingIntent(fixture.BINDING,UUID(self.c.f.journal._header["journal_id"]),
            self.c.f.journal.state.book.state_digest,self.c.f.now-1,self.c.f.now)
        lease=self.c.f.provider(fixture.BINDING,fixture.OWNER)
        def transport(packet):
            calls.append(packet.axis)
            if packet.axis in ("wallet","positions"):
                return self.c.native(SignedBasketRequest(lease,scope,packet.axis,timestamp_ms=self.c.f.now))
            if packet.axis=="BTCUSDT":
                return response(dict(marginCoin="USDT",marginMode="isolated",posMode="one_way_mode",
                    assetMode="single",isolatedLongLever="2"),at=self.c.f.now)
            return response(dict(entrustedList=[],endId=None),at=self.c.f.now)
        native=DemoH1NativeGuard(self.c.f.provider,self.c.policy,lambda:None,transport=transport,
            milliseconds=lambda:self.c.f.now)
        plan=self.c.f.journal.state.book.signal.profile.plan
        i=plan.symbols.index("BTCUSDT");contract=plan.contracts[i];rule=plan.grid_rules[i]
        grid=BasketMarketGrid("BTCUSDT",contract.quantity_step,rule.price_tick,contract.minimum_quantity,
            contract.minimum_notional,rule.maximum_market_quantity,plan.approved_policy_digest)
        basket=self.c.f.journal.state.book.signal.economic.ledger.baskets[i]
        intent=BasketExitIntent(fixture.BINDING,UUID(self.c.f.journal._header["journal_id"]),
            "synthetic-admission","b"*64,grid,basket.cycle,basket.quantity,D(65000),
            basket.quantity,basket.average_entry,self.c.f.now)
        receipt=self.c.f.journal.receipt
        native.admit(self.c.f.journal,intent,receipt,fixture.OWNER)
        count=len(calls)
        native.admit(self.c.f.journal,intent,receipt,fixture.OWNER)
        self.assertEqual(len(calls),count)
        self.c.f.revoked=True
        with self.assertRaises(Exception):native.admit(self.c.f.journal,intent,receipt,fixture.OWNER)
        self.c.f.revoked=False
        self.c.f.now+=5001
        native.admit(self.c.f.journal,intent,receipt,fixture.OWNER)
        self.assertGreater(len(calls),count)
