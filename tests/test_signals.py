import unittest
from decimal import Decimal
from workers.tracker import calculate_pnl

class TestSignalLogic(unittest.TestCase):
    def test_pnl_calculation_long(self):
        class MockSignal:
            entry_price_hit = Decimal('60000')
            direction = 'LONG'

        signal = MockSignal()
        pnl = calculate_pnl(signal, Decimal('66000'))
        self.assertEqual(pnl, 10.0)

        pnl = calculate_pnl(signal, Decimal('54000'))
        self.assertEqual(pnl, -10.0)

    def test_pnl_calculation_short(self):
        class MockSignal:
            entry_price_hit = Decimal('60000')
            direction = 'SHORT'

        signal = MockSignal()
        pnl = calculate_pnl(signal, Decimal('54000'))
        self.assertEqual(pnl, 10.0)

        pnl = calculate_pnl(signal, Decimal('66000'))
        self.assertEqual(pnl, -10.0)

if __name__ == '__main__':
    unittest.main()
