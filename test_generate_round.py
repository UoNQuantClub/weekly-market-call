import sqlite3
import tempfile
import unittest
from pathlib import Path

from generate_round import get_combined_factors


class CombinedFactorsTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "factors.db"
        conn = sqlite3.connect(self.db_path)
        try:
            conn.executescript(
                """
                CREATE TABLE members (member_id TEXT PRIMARY KEY);
                CREATE TABLE factor_events (
                    member_id TEXT,
                    event_type TEXT,
                    points REAL
                );
                INSERT INTO members VALUES
                    ('UON-QFC-2026-003'),
                    ('UON-QFC-2026-004'),
                    ('UON-QFC-2026-005');
                INSERT INTO factor_events VALUES
                    ('UON-QFC-2026-003', 'ACTIVE', 0),
                    ('UON-QFC-2026-004', 'ACTIVE', 10),
                    ('UON-QFC-2026-005', 'ACTIVE', 20),
                    ('UON-QFC-2026-003', 'BOOTCAMP_WEEK', 0),
                    ('UON-QFC-2026-004', 'BOOTCAMP_WEEK', 20),
                    ('UON-QFC-2026-005', 'BOOTCAMP_WEEK', 10);
                """
            )
        finally:
            conn.close()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_normalizes_and_averages_both_factor_types(self):
        factors = get_combined_factors(str(self.db_path), ())

        self.assertAlmostEqual(factors["UON-QFC-2026-003"], 0.0)
        self.assertAlmostEqual(factors["UON-QFC-2026-004"], 0.75)
        self.assertAlmostEqual(factors["UON-QFC-2026-005"], 0.75)

    def test_excludes_members_before_normalizing(self):
        factors = get_combined_factors(
            str(self.db_path), ("UON-QFC-2026-005",)
        )

        self.assertEqual(set(factors), {"UON-QFC-2026-003", "UON-QFC-2026-004"})
        self.assertAlmostEqual(factors["UON-QFC-2026-003"], 0.0)
        self.assertAlmostEqual(factors["UON-QFC-2026-004"], 1.0)

    def test_returns_empty_mapping_when_no_members_match(self):
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute("DELETE FROM members")
            conn.commit()
        finally:
            conn.close()

        self.assertEqual(get_combined_factors(str(self.db_path), ()), {})


if __name__ == "__main__":
    unittest.main()
