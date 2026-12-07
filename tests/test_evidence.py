import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from evidence import analyze,retrieve
class EvidenceTests(unittest.TestCase):
 def test_retrieval(self): self.assertEqual(retrieve('uplift')[0][0],'uplift')
 def test_workflow(self):
  r=analyze('分享'); self.assertEqual([x[0] for x in r['results']],['sharing','behavior','missing','sensitivity']); self.assertEqual(r['results'][0][2].iloc[0].arm,'NegativeEmotions')
 def test_multiple(self): self.assertEqual(len(analyze('能源 年龄')['results']),2)
 def test_unknown(self):
  with self.assertRaises(ValueError): analyze('unrelated')
