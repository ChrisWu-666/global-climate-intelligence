"""Smoke tests for data powering the public dashboard. No raw participant data required."""
import sys
import unittest
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'app'))

from ai_analyst import local_sql,execute


class DashboardDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects=pd.read_csv(ROOT/'outputs/real_experiment/effects.csv')
        cls.missing=pd.read_csv(ROOT/'outputs/real_experiment/missingness.csv')

    def test_outcome_arms_match(self):
        for outcome in ('SHAREcc','WEPTcc','belief','policy'):
            arms=self.effects.loc[self.effects.outcome==outcome,'arm']
            self.assertEqual(len(arms),11)
            self.assertTrue(arms.is_unique)
            self.assertTrue(set(arms).issubset(set(self.missing.arm)))

    def test_confidence_interval_contains_point_estimate(self):
        e=self.effects
        self.assertTrue((e.ci_low<=e.effect).all())
        self.assertTrue((e.effect<=e.ci_high).all())
        self.assertTrue(e.holm_p.between(0,1).all())

    def test_sharing_units_and_missingness(self):
        row=self.effects.query("arm=='NegativeEmotions' and outcome=='SHAREcc'").iloc[0]
        self.assertAlmostEqual(row.effect*100,10.692233996126888,places=4)
        control=float(self.missing.loc[self.missing.arm=='Control','SHAREcc'].iloc[0])
        treated=float(self.missing.loc[self.missing.arm=='NegativeEmotions','SHAREcc'].iloc[0])
        self.assertGreater(treated,control)

    def test_local_demo_questions(self):
        questions=('Which strategies improve sharing?','Compare behavior outcomes',
                   'Show missingness by experiment arm','Show energy transition leaders',
                   'Show age gap','Show uplift evaluation','Show sensitivity bounds','Show metrics')
        for question in questions:
            with self.subTest(question=question):
                frame=execute(local_sql(question))
                self.assertGreater(len(frame),0)
