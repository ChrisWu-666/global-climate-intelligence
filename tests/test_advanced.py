import unittest
from pathlib import Path
import pandas as pd
R=Path(__file__).resolve().parents[1]/'outputs'
class AdvancedTests(unittest.TestCase):
 def test_kpis(self):
  d=pd.read_csv(R/'kpi_detail.csv'); self.assertEqual(d.metric.nunique(),15); self.assertFalse(d.duplicated(['country','age','education','grain','metric']).any()); self.assertTrue(d.value_pct.dropna().between(0,100).all())
 def test_statistics(self):
  d=pd.read_csv(R/'age_statistics.csv'); self.assertTrue((d.holm_p>=d.p_value-1e-10).all()); self.assertTrue(d.holm_p.between(0,1).all())
 def test_clusters(self):
  d=pd.read_csv(R/'country_clusters.csv'); self.assertFalse(d.country.duplicated().any()); self.assertNotIn('Global',d.country.tolist())
