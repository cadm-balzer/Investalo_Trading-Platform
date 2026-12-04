"""Internal exact averages never become rounded native order parameters."""
from dataclasses import replace
from decimal import Decimal
import unittest

import test_demo_basket_orders as fixture
from investalo_bitget.futures_demo import DemoRejected, number, text, digest
from investalo_bitget.futures_demo_basket import (
    BasketExitIntent, BasketRequestPlan, owned_average, owned_average_text,
)

D=Decimal
AVERAGE=D("8.73861184210526315789473684210664474")


class OwnedAverageTests(unittest.TestCase):
    def setUp(self):
        self.f=fixture.BasketNativeTests();self.f.setUp()
        self.intent=self.f.dispatcher()._intent(self.f.journal.state,fixture.OWNER)

    def tearDown(self):
        self.f.tearDown()

    def test_internal_average_is_exact_but_native_wire_bounds_stay_strict(self):
        self.assertEqual(owned_average(AVERAGE),AVERAGE)
        self.assertEqual(owned_average_text(AVERAGE),str(AVERAGE))
        for native in (number,text):
            with self.assertRaises(DemoRejected):native(AVERAGE)
        for value in (D("NaN"),D("Infinity"),D(-1),D("1e31"),D("1e-67"),D(0),"8.7"):
            with self.subTest(value=value),self.assertRaises(DemoRejected):owned_average(value)
        self.assertEqual(owned_average(D(0),zero=True),0)

    def test_owned_buy_and_exit_intents_keep_full_average_out_of_wire(self):
        original=self.intent
        buy=replace(original,before_quantity=D(".001"),before_average=AVERAGE)
        close=BasketExitIntent(buy.binding,buy.journal_id,"precise-close","f"*64,buy.grid,1,
            buy.quantity,buy.planning_price,buy.quantity,AVERAGE,buy.prepared_ms)
        for intent in (buy,close):
            packet=BasketRequestPlan(intent,"place")
            self.assertEqual(intent.before_average,AVERAGE)
            self.assertNotIn(str(AVERAGE).encode(),packet.body)
        for field in ("planning_price","planned_margin","quantity"):
            with self.subTest(field=field),self.assertRaises(DemoRejected):
                replace(original,**{field:AVERAGE})

    def test_original_intent_digest_remains_byte_compatible(self):
        i=self.intent
        key=dict(version="bitget-classic-demo-basket-market/1",binding=i.binding.record(),
            journal=str(i.journal_id),command=i.command_id)
        old=dict(key,order=i.order_digest,grid=i.grid.record(),stage=i.stage,cycle=i.cycle,
            quantity=text(i.quantity),planning_price=text(i.planning_price),
            planned_margin=text(i.planned_margin),before_quantity=text(i.before_quantity),
            before_average=text(i.before_average),prepared_ms=i.prepared_ms)
        self.assertEqual(i.intent_digest,digest(old))
