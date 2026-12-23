"""Rank destinations' travel months using an explainable weather preference score."""
from pathlib import Path
import argparse
import calendar
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "monthly_weather.csv"
OUTPUTS = ROOT / "outputs"
MONTHS = list(calendar.month_abbr)[1:]
REQUIRED = ["destination", "year", "month", "temperature_c", "rainfall_mm"]

def load_weather(path=DATA):
    df = pd.read_csv(path)
    missing = set(REQUIRED) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    df = df[REQUIRED].copy()
    for col in REQUIRED[1:]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["destination"] = df["destination"].astype("string").str.strip()
    df = df.dropna(subset=REQUIRED)
    df = df[(df.destination != "") & df.month.between(1, 12)
            & (df.month % 1 == 0) & (df.year % 1 == 0)
            & df.temperature_c.between(-60, 60) & (df.rainfall_mm >= 0)]
    df = df.drop_duplicates(subset=["destination", "year", "month"])
    if df.empty:
        raise ValueError("No valid weather records.")
    return df

def rank_months(df, ideal=23.0, rain_limit=150.0):
    if not -60 <= ideal <= 60 or not 0 < rain_limit < float("inf"):
        raise ValueError("Ideal temperature must be -60 to 60 C; rainfall limit must be positive.")
    monthly = df.groupby(["destination", "month"], as_index=False).agg(
        temperature_c=("temperature_c", "mean"),
        rainfall_mm=("rainfall_mm", "mean"),
        observations=("year", "size"),
    )
    monthly["temperature_score"] = (1 - (monthly.temperature_c - ideal).abs()/15).clip(0,1)*100
    monthly["rain_score"] = (1 - monthly.rainfall_mm/rain_limit).clip(0,1)*100
    monthly["suitability_score"] = (.6*monthly.temperature_score + .4*monthly.rain_score)
    monthly["month_name"] = monthly.month.astype(int).map(lambda m: calendar.month_name[m])
    return monthly.sort_values(["destination","suitability_score","month"], ascending=[True,False,True]).reset_index(drop=True)

def make_charts(monthly, best, output):
    sns.set_theme(style="whitegrid")
    heat = monthly.pivot(index="destination", columns="month", values="suitability_score").reindex(columns=range(1,13))
    fig, ax = plt.subplots(figsize=(12,5.8))
    sns.heatmap(heat, vmin=0, vmax=100, cmap="YlGnBu", annot=True, fmt=".0f",
                xticklabels=MONTHS, linewidths=.4, cbar_kws={"label":"Suitability / 100"}, ax=ax)
    ax.set(title="Monthly travel suitability (synthetic weather)", xlabel="Month", ylabel="Destination")
    fig.tight_layout(); fig.savefig(output/"monthly_suitability_heatmap.png", dpi=160); plt.close(fig)

    fig, ax = plt.subplots(figsize=(9,5.5))
    order = best.sort_values("suitability_score")
    ax.barh(order.destination, order.suitability_score, color="#158a9b")
    for i, row in enumerate(order.itertuples()):
        ax.text(row.suitability_score-1, i, f"{row.month_name}  {row.suitability_score:.1f}",
                va="center", ha="right", color="white" if row.suitability_score>30 else "black", fontsize=9)
    ax.set(xlim=(0,100), xlabel="Suitability score / 100", title="Best month for each destination (synthetic weather)")
    fig.tight_layout(); fig.savefig(output/"best_months.png", dpi=160); plt.close(fig)

    fig, (a,b) = plt.subplots(2,1, figsize=(11,8), sharex=True)
    for city, group in monthly.groupby("destination"):
        group = group.sort_values("month")
        a.plot(group.month, group.temperature_c, marker="o", markersize=3, label=city)
        b.plot(group.month, group.rainfall_mm, marker="o", markersize=3, label=city)
    a.set(ylabel="Mean temperature (°C)", title="Illustrative monthly weather profiles")
    b.set(ylabel="Mean rainfall (mm)", xlabel="Month", xticks=list(range(1,13)), xticklabels=MONTHS)
    a.legend(ncol=4, fontsize=8)
    fig.tight_layout(); fig.savefig(output/"weather_profiles.png", dpi=160); plt.close(fig)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", help="Show top three months for this city")
    parser.add_argument("--ideal-temp", type=float, default=23, help="Preferred temperature in Celsius")
    parser.add_argument("--rain-limit", type=float, default=150, help="Rainfall penalty threshold in mm")
    args = parser.parse_args()
    try:
        df = load_weather()
        monthly = rank_months(df, args.ideal_temp, args.rain_limit)
        if args.destination:
            match = monthly.destination.str.casefold() == args.destination.strip().casefold()
            if not match.any():
                parser.error("Unknown destination. Choices: " + ", ".join(sorted(monthly.destination.unique())))
            print("\nTop 3 months for", monthly.loc[match,"destination"].iloc[0])
            print(monthly.loc[match,["month_name","temperature_c","rainfall_mm","suitability_score"]].head(3).round(1).to_string(index=False))
    except ValueError as exc:
        parser.error(str(exc))
    best = monthly.groupby("destination", as_index=False).head(1).sort_values("destination")
    OUTPUTS.mkdir(exist_ok=True)
    monthly.round(2).to_csv(OUTPUTS/"monthly_scores.csv", index=False)
    best.round(2).to_csv(OUTPUTS/"best_months.csv", index=False)
    make_charts(monthly,best,OUTPUTS)
    print("\n=== PERFECT SEASON FINDER ===")
    print(f"Valid readings: {len(df)} | Destinations: {df.destination.nunique()} | Monthly scores: {len(monthly)}")
    print(f"Preference: {args.ideal_temp:g} C, rainfall penalty threshold {args.rain_limit:g} mm")
    print(best[["destination","month_name","temperature_c","rainfall_mm","suitability_score"]].round(1).to_string(index=False))
    print(f"\nSaved three charts and two CSV summaries in {OUTPUTS}")
    print("Synthetic teaching dataset only; not a weather forecast or actual climate observations.")

if __name__ == "__main__":
    main()
