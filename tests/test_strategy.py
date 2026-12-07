import sys, unittest
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from strategy import compare
class StrategyTest(unittest.TestCase):
    def test_real_outputs(self):
        e=pd.read_csv(Path(__file__).resolve().parents[1]/'outputs/real_experiment/effects.csv')
        d=compare(e,50000,5,-.1)
        self.assertEqual(len(d),11)
        self.assertTrue((d.reach==10000).all())
        self.assertFalse(bool(d.loc[d.arm=='NegativeEmotions','eligible'].iloc[0]))
    def test_invalid(self):
        with self.assertRaises(ValueError): compare(pd.DataFrame(),1,0,0)
