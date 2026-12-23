"""Generate fictional weather readings for demonstrating the analysis."""
from pathlib import Path
import csv
import random

ROOT = Path(__file__).resolve().parents[1]
# Hand-authored illustrative profiles: monthly mean temperature (C), rainfall (mm).
PROFILES = {
    "Goa": ([26,26,28,29,30,28,27,27,27,28,27,26], [1,0,1,8,65,850,900,650,250,100,25,5]),
    "Delhi": ([14,17,23,29,33,34,31,30,29,26,20,15], [20,15,12,13,25,70,220,240,110,15,5,10]),
    "Bengaluru": ([21,23,26,28,27,24,23,23,24,24,22,21], [4,7,15,45,105,85,100,125,180,150,50,15]),
    "Jaipur": ([15,18,24,30,34,34,31,29,29,26,21,16], [7,8,5,6,20,55,190,210,75,15,5,4]),
    "Manali": ([1,3,7,12,16,19,20,19,16,11,6,3], [75,100,95,65,55,70,170,160,75,30,20,45]),
    "Ooty": ([15,16,18,20,20,18,17,17,17,17,16,15], [12,10,20,65,110,100,130,110,150,190,120,50]),
    "Mumbai": ([24,25,27,29,30,29,27,27,28,29,28,25], [1,0,1,1,20,480,800,520,320,75,15,3]),
    "Kochi": ([27,28,29,30,29,28,27,27,28,28,28,27], [20,25,45,110,260,700,580,390,300,320,150,45]),
}

def main():
    rng = random.Random(42)
    path = ROOT / "data" / "monthly_weather.csv"
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["destination", "year", "month", "temperature_c", "rainfall_mm"])
        for city, (temps, rain) in sorted(PROFILES.items()):
            for year in range(2022, 2025):
                for month, (t, r) in enumerate(zip(temps, rain), 1):
                    writer.writerow([city, year, month, round(t+rng.uniform(-1.5,1.5),1),
                                     round(max(0,r*rng.uniform(.8,1.2)),1)])
    print(f"Created {len(PROFILES)*36} synthetic records: {path}")

if __name__ == "__main__":
    main()
