"""Native per-fill rounding stays inside the existing financial precision."""
from decimal import Decimal, localcontext, ROUND_CEILING, ROUND_HALF_EVEN
import unittest

from investalo_trading.futures_broker_margin import native_average_matches

D=Decimal


class NativeAverageTests(unittest.TestCase):
    def test_actual_third_link_buy_keeps_exact_cost_and_matches_native_rounding(self):
        with localcontext() as context:
            context.prec=160
            exact=(D(152)*D("8.73861184210526315789473684210664474")
                   +D("920.116"))/D(272)
            reported=D("8.266121323531")
            self.assertGreater(abs(reported-exact),D("1e-12"))
            self.assertLess(abs(reported-exact)*272,D("1e-8"))
            self.assertTrue(native_average_matches(reported,exact,D(272),D(".001")))

    def test_all_five_stages_with_multiple_partial_fills_and_restarts(self):
        for rounding in (ROUND_CEILING,ROUND_HALF_EVEN):
            with self.subTest(rounding=rounding),localcontext() as context:
                context.prec=160
                quantity=D(65);cost=D(65)*D("8.927");reported=D("8.927")
                for stage,parts in enumerate((2,7,3,11),start=2):
                    price=D("8.6")*D(".93")**(stage-2)
                    for part in range(parts):
                        size=D(7+part)
                        fill=price+D(part)*D(".001")
                        reported=((quantity*reported+size*fill)/(quantity+size)).quantize(
                            D("1e-12"),rounding=rounding)
                        cost+=size*fill;quantity+=size
                    expected=cost/quantity
                    self.assertTrue(native_average_matches(reported,expected,quantity,D(".001")))
                    self.assertTrue(native_average_matches(D(str(reported)),D(str(expected)),
                        D(str(quantity)),D(".001")))

    def test_cash_boundary_is_exact_and_larger_drift_is_rejected(self):
        self.assertTrue(native_average_matches(D("8.00000000400000000000"),
            D(8),D(10),D(".001")))
        self.assertFalse(native_average_matches(D("8.00000000400000000001"),
            D(8),D(10),D(".001")))
        self.assertFalse(native_average_matches(D("8.000001000000"),D(8),D(272),D(".001")))

    def test_existing_reported_unit_allowance_is_preserved(self):
        self.assertTrue(native_average_matches(D("8.123"),D("8.1239"),D("1e9"),D(".001")))
        self.assertFalse(native_average_matches(D("8.123"),D("8.1241"),D("1e9"),D(".001")))

    def test_tick_remains_an_independent_ceiling_even_for_tiny_quantity(self):
        self.assertFalse(native_average_matches(D("8.002000000000"),
            D(8),D("1e-8"),D(".001")))

    def test_invalid_or_unowned_zero_positions_do_not_match(self):
        for bad in (D(0),D(-1),D("NaN"),D("Infinity"),"8",None):
            for index in range(4):
                values=[D(8),D(8),D(272),D(".001")]
                values[index]=bad
                with self.subTest(index=index,bad=bad):
                    self.assertFalse(native_average_matches(*values))
