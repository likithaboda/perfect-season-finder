import sys
import unittest
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from season_finder import load_weather, rank_months

class SeasonFinderTests(unittest.TestCase):
    def test_dataset(self):
        df = load_weather()
        self.assertEqual(len(df), 288)
        self.assertEqual(df.destination.nunique(), 8)
        self.assertEqual(len(rank_months(df)), 96)
    def test_preferred_weather(self):
        df = pd.DataFrame({"destination":["Demo"]*3,"year":[2024]*3,"month":[1,2,3],
                           "temperature_c":[23,23,38],"rainfall_mm":[0,150,0]})
        ranked = rank_months(df)
        self.assertEqual(ranked.iloc[0].month,1)
        self.assertEqual(ranked.iloc[0].suitability_score,100)
        self.assertTrue(ranked.suitability_score.between(0,100).all())
    def test_preference_change(self):
        df = pd.DataFrame({"destination":["Demo"]*2,"year":[2024]*2,"month":[1,2],
                           "temperature_c":[15,30],"rainfall_mm":[0,0]})
        self.assertEqual(rank_months(df,ideal=15).iloc[0].month,1)
        self.assertEqual(rank_months(df,ideal=30).iloc[0].month,2)
    def test_invalid_threshold(self):
        with self.assertRaises(ValueError):
            rank_months(load_weather(),rain_limit=0)

if __name__ == "__main__":
    unittest.main()
