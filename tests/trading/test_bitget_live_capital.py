from decimal import Decimal as D
import unittest

from investalo_trading.bitget_live_capital import LiveBasketReservation, new_live_basket_budget


class BitgetLiveCapitalTests(unittest.TestCase):
    def test_only_the_approved_part_of_the_wallet_funds_new_baskets(self):
        budget = new_live_basket_budget(approved_capital=D("5000"), broker_available=D("10000"),
                                       basket_limit=3, reservations=())
        self.assertEqual(budget, D("1666.66666666"))
        self.assertLessEqual(budget * 3, D("5000"))

    def test_budget_changes_never_modify_or_free_existing_reservations(self):
        opened = LiveBasketReservation(D("2000"), D("1550"))
        pending = LiveBasketReservation(D("1800"), D("1800"))
        entries = (opened, pending)
        with self.subTest("capital reduced below the commitments"):
            self.assertEqual(new_live_basket_budget(approved_capital=D("3000"), broker_available=D("10000"),
                                                     basket_limit=3, reservations=entries), D("0"))
        with self.subTest("free margin is already reduced by manual orders and posted collateral"):
            self.assertEqual(new_live_basket_budget(approved_capital=D("6000"), broker_available=D("4000"),
                                                     basket_limit=3, reservations=entries), D("650"))
        with self.subTest("future funds use the new limit when free margin permits"):
            self.assertEqual(new_live_basket_budget(approved_capital=D("6000"), broker_available=D("10000"),
                                                     basket_limit=3, reservations=entries), D("2200"))
        self.assertEqual(opened.total, D("2000"))
        self.assertEqual(pending.total, D("1800"))

    def test_unavailable_margin_gives_no_new_budget(self):
        self.assertEqual(new_live_basket_budget(approved_capital=D("3000"), broker_available=D("-2"),
                                                 basket_limit=3, reservations=()), D("0"))
        with self.assertRaises(ValueError):
            new_live_basket_budget(approved_capital=D("NaN"), broker_available=D("200"),
                                   basket_limit=3, reservations=())
