import tempfile
import unittest
from pathlib import Path
import main


class CasesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_db = main.DB
        main.DB = Path(self.tmp.name) / "test.db"
        main.initialize()
        self.case = dict(case_id="A1", happened_at="2026-12-17T14:23", merchandise="Item",
                         quantity="3", price="10.10", recovered=False)

    def tearDown(self):
        main.DB = self.old_db
        self.tmp.cleanup()

    def test_loss_calculation_and_filter(self):
        main.add_case(self.case)
        main.add_case({**self.case, "case_id": "A2", "recovered": True})
        summary = main.summarize(main.get_cases())
        self.assertEqual(summary["total_cents"], 6060)
        self.assertEqual(summary["loss_cents"], 3030)
        self.assertEqual(summary["recovery_rate"], 50)
        self.assertEqual(len(main.get_cases("2026-12-17", "loss")), 1)
        self.assertEqual(main.get_cases("2026-12-16"), [])

    def test_invalid_and_duplicate(self):
        with self.assertRaises(ValueError):
            main.add_case({**self.case, "quantity": "-1"})
        with self.assertRaises(ValueError):
            main.add_case({**self.case, "price": "NaN"})
        main.add_case(self.case)
        with self.assertRaises(ValueError):
            main.add_case(self.case)

    def test_demo_idempotent(self):
        main.seed_demo()
        main.seed_demo()
        self.assertEqual(len(main.get_cases()), 12)
