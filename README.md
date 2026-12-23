# Perfect Season Finder

A Python portfolio project that recommends suitable travel months for eight Indian destinations based on configurable temperature and rainfall preferences. It demonstrates data cleaning, exploratory data analysis, a transparent recommendation algorithm, and visualization.

**Dataset disclosure:** The 288 monthly readings covering sample years 2022–2024 are synthetic, generated from hand-written illustrative profiles with random variation. They are not measured climate records, and the recommendations are not actual travel or weather forecasts.

## Technology
Python, Pandas, Matplotlib, Seaborn, CSV, unittest.

## Run in VS Code (Windows)
Open the folder containing this README, then open Terminal → New Terminal.

```powershell
py -m pip install -r requirements.txt
py src/season_finder.py
```

Optional preference example:

```powershell
py src/season_finder.py --destination "Goa" --ideal-temp 27 --rain-limit 100
```

This displays the top three months for Goa and updates all output files using the selected preferences. On macOS/Linux, use python3 instead of py.

Regenerate the deterministic dataset: `py src/generate_data.py`.
Run tests: `py -m unittest discover -s tests -v`.

## Data dictionary
| Column | Meaning |
|---|---|
| destination | Indian travel destination |
| year | Fictional sample year |
| month | Calendar month 1–12 |
| temperature_c | Synthetic monthly mean temperature in Celsius |
| rainfall_mm | Synthetic total monthly rainfall in millimetres |

## Method
1. Read the CSV with Pandas, convert numeric fields, drop invalid/missing rows and duplicate city-year-month records.
2. Aggregate by destination and month; calculate mean temperature and rainfall across sample years.
3. Score each month (0–100). Default preferred temperature: 23°C; rainfall penalty threshold: 150 mm.
   - Temperature score = 100 × max(0, 1 − |mean temperature − ideal temperature| / 15)
   - Rain score = 100 × max(0, 1 − mean rainfall / threshold)
   - Suitability = 0.6 × temperature score + 0.4 × rain score
4. Rank each destination's months by descending suitability; break ties by earliest calendar month.
5. Export monthly rankings and top months, then generate charts.

A score of 100 means a perfect match to the chosen temperature with zero rainfall; 0 indicates the least suitable conditions under this rule. This is a rule-based recommendation, not a machine learning model or a probability.

## Results (default settings)

![Monthly suitability heatmap](outputs/monthly_suitability_heatmap.png)

![Best months](outputs/best_months.png)

![Weather profiles](outputs/weather_profiles.png)

- `outputs/monthly_scores.csv`: all 96 city-month scores.
- `outputs/best_months.csv`: highest-scoring month for each destination.

## Project files
- `src/generate_data.py`: reproducible synthetic dataset generator.
- `src/season_finder.py`: cleaning, scoring, CLI and charts.
- `data/monthly_weather.csv`: 288 synthetic monthly readings.
- `outputs/`: example charts and summary tables.
- `tests/test_season_finder.py`: automated tests.

## Limitations and future work
The 60/40 weights and penalty scales are design choices, not validated tourism criteria. Monthly averages hide daily variation and extreme events. The model does not account for humidity, crowds, budgets, personal safety or activities. Future work could use licensed official climate normals, validate recommendations and add an interactive dashboard.

## Portfolio summary
Built and tested a rule-based Python travel-month recommendation workflow using 288 synthetic weather readings. Applied Pandas aggregation and configurable scoring; visualized scores and monthly weather using Matplotlib and Seaborn.
