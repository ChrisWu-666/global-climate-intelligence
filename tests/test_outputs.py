import sqlite3,unittest
from pathlib import Path
class TestOutputs(unittest.TestCase):
 @unittest.skipUnless((Path(__file__).resolve().parents[1]/'outputs/climate.sqlite').exists(), "Local SQLite artifact not distributed; run src/build.py with source workbook")
 def test_integrity(self):
  with sqlite3.connect(Path(__file__).resolve().parents[1]/'outputs/climate.sqlite') as c:
   self.assertEqual(c.execute('SELECT COUNT(*) FROM fact_survey').fetchone()[0],45784)
   self.assertEqual(c.execute('SELECT COUNT(*) FROM survey_detail').fetchone()[0],45784)
   self.assertEqual(c.execute('SELECT COUNT(*) FROM energy_support WHERE rapid_support_pct NOT BETWEEN 0 AND 100').fetchone()[0],0)
   self.assertEqual(c.execute('SELECT COUNT(*) FROM age_gap WHERE gap_pp != young_pct-older_pct').fetchone()[0],0)
if __name__=='__main__': unittest.main()
