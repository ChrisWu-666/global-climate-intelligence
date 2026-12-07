import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from ai_analyst import execute,local_sql
class TestAI(unittest.TestCase):
    def test_energy(self): self.assertEqual(len(execute(local_sql('能源'))),10)
    def test_sharing(self): self.assertEqual(len(execute(local_sql('分享'))),11)
    def test_write(self):
        with self.assertRaises(Exception): execute('DELETE FROM effects')
    def test_multiple(self):
        with self.assertRaises(Exception): execute('SELECT 1; DROP TABLE effects')
    def test_extension(self):
        with self.assertRaises(Exception): execute("SELECT load_extension('x')")
    def test_unknown(self):
        with self.assertRaises(ValueError): local_sql('unrelated question')
