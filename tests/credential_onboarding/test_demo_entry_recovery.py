"""Real RSI/journal/AEAD/consumer, precise native quote and post-fill funding."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal, localcontext
import json
import unittest
from uuid import UUID

import test_demo_h1_worker as fixture
from test_futures_capital_signals import hour
from investalo_bitget.futures_demo import DemoRejected
from investalo_credential_store.demo_basket_orders import SignedBasketRequest, milliseconds, basket_journal_intent
from investalo_credential_store.demo_basket_margin import BasketNativeMarginSource
from investalo_trading.futures_broker_journal import BrokerEntryJournal, _profile
from investalo_trading.futures_broker_view import basket_positions
from investalo_trading.futures_capital_research import prepare_capital_entry
from investalo_trading.futures_ledger import (
    apply_futures_event, LedgerCommand, BrokerFundingPayment, MarkBatch, EntryFill,
)

D = Decimal


class EntryRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.c = fixture.H1WorkerTests(); self.c.setUp()
        self.c.test_no_historical_buy_then_real_stage_margin_times2_and_native_fill()
        for price in [D(61000)]*20+[D(63440),D(57950)]:
            frame = hour(self.c.f.journal.state.book.signal,price,all_assets=True)
            self.c.f.journal.append("native_hour",frame=frame,
                expected_revision=self.c.f.journal.state.revision,at=frame.close_time)
        self.c.f.now = milliseconds(self.c.f.journal.state.as_of)
        self.c.new_ports()
        quotes = tuple(fixture.LedgerMark(s,D(57950))
            for s in self.c.f.journal.state.book.signal.profile.plan.symbols)
        self.c.f.journal.append("prices",trade=quotes,marks=quotes,event_id="second-stage-quotes",
            expected_revision=self.c.f.journal.state.revision,at=self.c.now())
        self.c.f.journal.append("prepare",symbol="BTCUSDT",planning_price=D(57950),
            command_id="precise-second-entry",expected_revision=self.c.f.journal.state.revision,at=self.c.now())
        self.c.quote = D("57950.0125")
        self.include_quote = False; self.funding = D(0); self.quote_override = None
        self.changes = {}
        self.source = BasketNativeMarginSource(transport=self.native,milliseconds=lambda:self.c.f.now,
            policy=self.c.policy)
        self.dispatcher = self.c.f.dispatcher(read_transport=self.native,order_transport=self.send,
            margin_resolver=None,margin_source=self.source,authorize_once=self.c.consumer,
            market_source=self.c.ports.market.read)

    def tearDown(self):
        self.c.tearDown()

    def send(self,packet):
        quantity,average = self.c.native_quantity,self.c.native_average
        result = self.c.send(packet)
        with localcontext() as ctx:
            ctx.prec = 36
            self.c.native_average = (quantity*average+(self.c.native_quantity-quantity)*self.c.quote)/self.c.native_quantity
        return result

    def native(self,packet):
        response = self.c.native(packet)
        if type(packet) is not SignedBasketRequest:
            return response
        raw = json.loads(response.body)
        if packet.plan.operation=="detail":
            raw["data"]["priceAvg"] = str(self.c.quote.quantize(D(".1")))
            raw["data"]["uTime"] = self.c.posts[-1]["at"]
            if self.include_quote:
                raw["data"]["quoteVolume"] = str(self.quote_override if self.quote_override is not None
                    else D(self.c.posts[-1]["size"])*self.c.quote)
        if packet.plan.operation=="positions" and self.funding:
            raw["data"][0]["totalFee"] = str(self.funding)
        if packet.plan.operation=="positions":
            raw["data"][0]["openPriceAvg"] = format(self.c.native_average,".12f")
            raw["data"][0].update(self.changes)
        if packet.plan.operation=="bills" and raw["data"]["bills"]:
            raw["data"]["bills"].sort(key=lambda r:int(r["billId"]),reverse=True)
            raw["data"]["endId"] = raw["data"]["bills"][-1]["billId"]
        return type(response)(response.status,json.dumps(raw).encode())

    def observe(self):
        return self.dispatcher.observe(context=fixture.OWNER,expected_revision=self.c.f.journal.state.revision)

    def pending_rounded(self):
        self.dispatcher.dispatch(context=fixture.OWNER,expected_revision=self.c.f.journal.state.revision)
        self.assertIsNotNone(self.observe().book.pending)
        self.assertFalse(self.c.f.journal.state.book.observation.position_matches)
        self.include_quote = True

    def fund_after_fill(self, amount=D("-.12"), *, isolated=None, before=False):
        self.c.f.now += 10
        self.funding += amount
        self.c.native_pnl += amount
        self.c.native_margin += amount if isolated is None else isolated
        self.c.trades.append(dict(billId="1000",symbol="BTCUSDT",coin="USDT",
            businessType="contract_settle_fee",amount=str(amount),fee="0",feeByCoupon="",
            cTime=str(int(self.c.posts[-1]["at"])-1 if before else self.c.f.now)))
        self.c.f.now += 1

    def test_precise_quote_recovers_rounded_add_on_with_actual_isolated_funding_and_restore(self):
        self.pending_rounded(); self.fund_after_fill()
        result = self.observe()
        self.assertIsNone(result.book.pending)
        b = result.book.signal.economic.ledger.baskets[1]
        self.assertEqual(b.quantity,self.c.native_quantity)
        self.assertLess(abs(b.average_entry-self.c.native_average),D("1e-24"))
        self.assertEqual(b.isolated_balance,self.c.native_margin)
        self.assertEqual(b.funding_net,D("-.12"))
        self.assertEqual(len(result.book.signal.economic.stages),2)
        self.assertEqual(len(result.funding_ids),1)
        self.assertFalse(result.book.signal.economic.ledger.halted)
        self.assertEqual(basket_positions(result)[0]["entries"],2)
        self.assertEqual(len(self.c.posts),2)  # Original two buys only, no replayed POST.
        receipt = self.c.f.journal.receipt
        header = self.c.f.journal._header
        self.c.f.journal.close()
        self.c.f.journal = BrokerEntryJournal.restore(self.c.f.path,journal_id=UUID(header["journal_id"]),
            profile_digest=_profile(header["profile"]).profile_digest,minimum_receipt=receipt)
        self.assertEqual(self.c.f.journal.state,result)

    def test_quote_refinement_without_funding_does_not_relax_price_precision(self):
        self.pending_rounded()
        self.assertIsNone(self.observe().book.pending)
        self.assertLess(abs(self.c.f.journal.state.book.signal.economic.ledger.baskets[1].average_entry-
            self.c.native_average),D("1e-24"))

    def test_inconsistent_quote_or_foreign_position_stays_pending(self):
        self.pending_rounded()
        self.quote_override = D(1)
        self.assertIsNotNone(self.observe().book.pending)
        self.quote_override = None; self.changes = dict(total="999")
        self.assertIsNotNone(self.observe().book.pending)
        self.assertEqual(len(self.c.posts),2)

    def test_wallet_funding_or_positive_credit_is_not_assumed_isolated(self):
        self.pending_rounded(); self.fund_after_fill(isolated=D(0))
        self.assertIsNotNone(self.observe().book.pending)
        self.assertEqual(len(self.c.f.journal.state.book.signal.economic.stages),1)

    def test_pre_fill_target_funding_stays_unconfirmed(self):
        self.pending_rounded(); self.fund_after_fill(before=True)
        self.assertIsNotNone(self.observe().book.pending)
        self.assertEqual(len(self.c.posts),2)

    def test_unchanged_unknown_polls_preserve_original_clock_and_bounded_journal(self):
        self.pending_rounded()
        self.include_quote = False
        before = self.c.f.journal.checkpoint()
        self.assertIsNotNone(self.observe().book.pending)
        self.assertEqual(self.c.f.journal.checkpoint(),before)

    def test_positive_target_funding_is_not_assumed_isolated(self):
        self.pending_rounded(); self.fund_after_fill(amount=D(".12"))
        self.assertIsNotNone(self.observe().book.pending)
        self.assertEqual(len(self.c.posts),2)

    def test_delayed_recovery_uses_actual_current_marks_without_manufacturing_an_exit(self):
        self.pending_rounded(); self.fund_after_fill()
        self.c.f.now += 40000
        result = self.observe()
        self.assertIsNone(result.book.pending)
        self.assertFalse(result.book.signal.economic.ledger.halted)
        self.assertTrue(all(not s.exit_reasons for s in result.book.signal.signals))
        self.assertEqual(len(self.c.posts),2)

    def test_prior_native_funding_is_not_missing_entry_principal_and_is_never_restored(self):
        ledger = self.c.f.journal.state.book.signal.economic.ledger
        def apply(state,payload,event,at):
            p=state.plan
            return apply_futures_event(state,LedgerCommand(p.tenant_id,p.account_id,p.plan_digest,
                state.revision,event,at,payload)).state
        b=ledger.baskets[1]
        at=ledger.as_of+timedelta(milliseconds=1)
        funded=apply(ledger,BrokerFundingPayment(b.symbol,b.cycle,b.quantity,D("-.12"),D("-.12"),
            D(".12"),at,"f"*64),"prior-funding",at)
        at+=timedelta(milliseconds=1)
        quotes=tuple(fixture.LedgerMark(s,D(61000)) for s in ledger.plan.symbols)
        valued=apply(funded,MarkBatch(quotes),"fresh-native-mark",at)
        at+=timedelta(milliseconds=1)
        filled=apply(valued,EntryFill(b.symbol,D(".001"),D(61000),D("30.5"),D(".0366"),D(2)),
            "actual-next-buy",at)
        self.assertFalse(filled.halted)
        self.assertEqual(filled.baskets[1].margin_committed-filled.baskets[1].isolated_balance,D(".12"))
        unsafe=apply(valued,EntryFill(b.symbol,D(".001"),D(61000),D("30.49"),D(".0366"),D(2)),
            "missing-real-principal",at)
        self.assertIn("entry_fill_initial_margin_breach",unsafe.halt_reasons)

    def test_native_add_on_admission_keeps_paid_funding_out_of_principal(self):
        state=self.c.f.journal.state.book.signal.economic
        b=state.ledger.baskets[1]
        at=state.as_of+timedelta(milliseconds=1)
        funded=apply_futures_event(state.ledger,LedgerCommand(
            state.ledger.plan.tenant_id,state.ledger.plan.account_id,state.ledger.plan.plan_digest,
            state.ledger.revision,"paid-funding",at,
            BrokerFundingPayment(b.symbol,b.cycle,b.quantity,D(-3),D(-3),
                D(3),at,"f"*64))).state
        at+=timedelta(milliseconds=1)
        funded=apply_futures_event(funded,LedgerCommand(
            funded.plan.tenant_id,funded.plan.account_id,funded.plan.plan_digest,
            funded.revision,"after-funding-mark",at,MarkBatch(tuple(
                fixture.LedgerMark(s,D(57950)) for s in funded.plan.symbols)))).state
        charged=replace(state,ledger=funded,as_of=at)
        admitted=prepare_capital_entry(charged,b.symbol,D(57950),at)
        self.assertTrue(admitted.allowed,admitted.reasons)
        self.assertEqual(charged.ledger.baskets[1].isolated_balance,b.isolated_balance-D(3))
        self.assertEqual(charged.ledger.baskets[1].funding_net,D(-3))
        self.assertEqual(charged.ledger.unposted_cash,state.ledger.unposted_cash)
        self.assertEqual(charged.ledger.equity,state.ledger.equity-D(3))
        # The original non-native policy still requires isolated principal.
        from unittest.mock import patch
        from investalo_trading.futures_broker_plan import CapitalBrokerPlan
        with patch.object(CapitalBrokerPlan,"native_entry_margin_uses_own_capital",False):
            legacy=prepare_capital_entry(charged,b.symbol,D(57950),at)
        self.assertIn("initial_margin_requirement",legacy.reasons)
        underfunded=replace(funded,baskets=tuple(
            replace(row,margin_committed=row.margin_committed-D(10),
                isolated_balance=row.isolated_balance-D(10)) if row.symbol==b.symbol else row
            for row in funded.baskets))
        short=prepare_capital_entry(replace(charged,ledger=underfunded),b.symbol,D(57950),at)
        self.assertIn("initial_margin_requirement",short.reasons)
        # More funding than the actual remaining isolated equity can absorb
        # still blocks trading; committed capital never becomes a top-up.
        unsafe=replace(funded,baskets=tuple(
            replace(row,isolated_balance=D(0)) if row.symbol==b.symbol else row
            for row in funded.baskets))
        rejected=prepare_capital_entry(replace(charged,ledger=unsafe),b.symbol,D(57950),at)
        self.assertFalse(rejected.allowed)
        self.assertIn("liquidation_requires_settlement",rejected.reasons)

    def test_recovered_average_does_not_block_next_asset_native_margin_capture(self):
        self.pending_rounded()
        self.assertIsNone(self.observe().book.pending)
        journal=self.c.f.journal
        frame=hour(journal.state.book.signal,D(57950),all_assets=True)
        journal.append("native_hour",frame=frame,expected_revision=journal.state.revision,at=frame.close_time)
        self.c.f.now=milliseconds(frame.close_time);self.c.new_ports()
        quotes=tuple(fixture.LedgerMark(s,D(57950)) for s in journal.state.book.signal.profile.plan.symbols)
        journal.append("prices",trade=quotes,marks=quotes,event_id="next-asset-quotes",
            expected_revision=journal.state.revision,at=self.c.now())
        journal.append("prepare",symbol="BNBUSDT",planning_price=D(57950),command_id="next-asset",
            expected_revision=journal.state.revision,at=self.c.now())
        intent=basket_journal_intent(journal,fixture.BINDING,journal.state,fixture.OWNER)
        ledger=journal.state.book.signal.economic.ledger
        average=ledger.baskets[1].average_entry
        self.assertGreater(abs(average.as_tuple().exponent),30)
        expected=tuple((b.symbol,b.quantity,b.average_entry,r.price_tick)
            for b,r in zip(ledger.baskets,ledger.plan.grid_rules,strict=True))
        lease=self.c.f.provider(intent.binding,fixture.OWNER)
        baseline=self.source.capture(lease,intent,context=fixture.OWNER,expected_positions=expected,
            guard=self.c.ports.guard)
        self.assertEqual(baseline.positions[0].quantity,self.c.native_quantity)
        self.changes={"openPriceAvg":str(baseline.positions[0].average_entry+D(".01"))}
        with self.assertRaises(DemoRejected):
            self.source.capture(lease,intent,context=fixture.OWNER,expected_positions=expected,
                guard=self.c.ports.guard)
        self.assertEqual(len(self.c.posts),2)  # Read-only capture sent no further buy.

    def test_partial_fill_rounding_survives_recovery_funding_and_next_native_baseline(self):
        self.pending_rounded();self.fund_after_fill()
        from decimal import ROUND_CEILING
        with localcontext() as context:
            context.prec=36
            self.c.native_average=self.c.native_average.quantize(
                D("1e-12"),rounding=ROUND_CEILING)+D("1e-12")
        result=self.observe()
        self.assertIsNone(result.book.pending)
        basket=result.book.signal.economic.ledger.baskets[1]
        self.assertNotEqual(basket.average_entry,self.c.native_average)
        self.assertFalse(result.book.signal.economic.ledger.halted)
        self.c.f.now+=1;self.c.new_ports()
        source=BasketNativeMarginSource(transport=self.native,milliseconds=lambda:self.c.f.now,
            policy=self.c.policy)
        from investalo_credential_store.demo_basket_funding import BasketNativeFundingSource
        dispatcher=self.c.f.dispatcher(read_transport=self.native,order_transport=self.send,
            margin_resolver=None,margin_source=source,funding_source=BasketNativeFundingSource(source),
            authorize_once=self.c.consumer)
        self.assertIsNotNone(dispatcher.funding(context=fixture.OWNER,
            expected_revision=self.c.f.journal.state.revision))
        journal=self.c.f.journal
        frame=hour(journal.state.book.signal,D(57950),all_assets=True)
        journal.append("native_hour",frame=frame,expected_revision=journal.state.revision,at=frame.close_time)
        self.c.f.now=milliseconds(frame.close_time);self.c.new_ports()
        quotes=tuple(fixture.LedgerMark(s,D(57950)) for s in journal.state.book.signal.profile.plan.symbols)
        journal.append("prices",trade=quotes,marks=quotes,event_id="rounded-next-quotes",
            expected_revision=journal.state.revision,at=self.c.now())
        journal.append("prepare",symbol="BNBUSDT",planning_price=D(57950),command_id="rounded-next",
            expected_revision=journal.state.revision,at=self.c.now())
        intent=basket_journal_intent(journal,fixture.BINDING,journal.state,fixture.OWNER)
        ledger=journal.state.book.signal.economic.ledger
        expected=tuple((b.symbol,b.quantity,b.average_entry,g.price_tick)
            for b,g in zip(ledger.baskets,ledger.plan.grid_rules,strict=True))
        lease=self.c.f.provider(intent.binding,fixture.OWNER)
        source.capture(lease,intent,context=fixture.OWNER,expected_positions=expected,guard=self.c.ports.guard)
        receipt=journal.receipt;header=journal._header
        journal.close()
        self.c.f.journal=BrokerEntryJournal.restore(self.c.f.path,journal_id=UUID(header["journal_id"]),
            profile_digest=_profile(header["profile"]).profile_digest,minimum_receipt=receipt)
        self.assertEqual(self.c.f.journal.receipt,receipt)
        self.assertEqual(len(self.c.posts),2)
