import unittest
import pandas as pd
from src.experiment import analyze
class ExperimentTests(unittest.TestCase):
 def test_known_difference(self):
  d=pd.DataFrame({'participant_id':range(8),'arm':['C']*4+['T']*4,'y':[1,2,3,4,3,4,5,6]})
  r=analyze(d,'C',['y']); self.assertAlmostEqual(r.effect.iloc[0],2); self.assertTrue(r.ci_low.iloc[0]<2<r.ci_high.iloc[0])
 def test_duplicate(self):
  d=pd.DataFrame({'participant_id':[1,1],'arm':['C','T'],'y':[1,2]})
  with self.assertRaises(ValueError): analyze(d,'C',['y'])
