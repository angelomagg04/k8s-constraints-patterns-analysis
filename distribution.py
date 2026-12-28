import argparse
from pathlib import Path

import pandas as pd


parser = argparse.ArgumentParser()
parser.add_argument("input_csv")
args = parser.parse_args()

path = Path(args.input_csv)

df = pd.read_csv(path)

# Conversione numerica e temporale
df["stars"] = pd.to_numeric(df["stars"], errors="coerce")
df["created_at"] = pd.to_datetime(df["created_at"], utc=True, errors="coerce")
df["pushed_at"] = pd.to_datetime(df["pushed_at"], utc=True, errors="coerce")

# Lifetime attivo: dalla creazione all'ultimo push
df["lifetime_days"] = (
    df["pushed_at"] - df["created_at"]
).dt.total_seconds() / 86400

df = df.dropna(subset=["full_name", "stars", "lifetime_days"])

print(f"Righe nel CSV: {len(df)}")
print(f"Repository distinte: {df['full_name'].nunique()}")
print(f"Duplicati: {df['full_name'].duplicated().sum()}")

# repository presenti in più file/path
repos = df.drop_duplicates("full_name").copy()

print(f"\nRepository analizzate: {len(repos)}")

# print("\n=== STELLE ===")
# print(repos["stars"].describe(
#     percentiles=[0.25, 0.50, 0.75, 0.90, 0.95, 0.99]
# ))

# print("\n=== LIFETIME IN GIORNI ===")
# print(repos["lifetime_days"].describe(
#     percentiles=[0.25, 0.50, 0.75, 0.90, 0.95, 0.99]
# ))

print("\n=== DISTRIBUZIONE STELLE ===")
stars_bins = [-1, 0, 1, 5, 10, 50, 100, 500, 1000, 5000, float("inf")]
stars_labels = [
    "0", "1", "2-5", "6-10", "11-50", "51-100",
    "101-500", "501-1000", "1001-5000", ">5000"
]

print(pd.cut(
    repos["stars"],
    bins=stars_bins,
    labels=stars_labels
).value_counts(sort=False))

print("\n=== DISTRIBUZIONE LIFETIME ===")
lifetime_bins = [-1, 30, 90, 180, 365, 730, 1095, 1825, float("inf")]
lifetime_labels = [
    "<=30 giorni", "31-90 giorni", "91-180 giorni",
    "181-365 giorni", "1-2 anni", "2-3 anni",
    "3-5 anni", ">5 anni"
]

print(pd.cut(
    repos["lifetime_days"],
    bins=lifetime_bins,
    labels=lifetime_labels
).value_counts(sort=False))

print("\n=== ULTIMA ATTIVITA' DELLE REPOSITORY ===")
print("\nUltimo push negli ultimi:")
now = pd.Timestamp.now(tz="UTC")
activity_windows = [2, 6, 9, 12]
activity_dates = repos["pushed_at"]

for months in activity_windows:
    cutoff = now - pd.DateOffset(months=months)
    active_repos = activity_dates.ge(cutoff).sum()
    percentage = active_repos / len(repos) * 100
    print(
        f"{months} mesi: {active_repos} repository "
        f"({percentage:.2f}%), dal {cutoff.date()} in poi"
    )

twelve_months_cutoff = now - pd.DateOffset(months=12)
older_repos = activity_dates.lt(twelve_months_cutoff).sum()
percentage = older_repos / len(repos) * 100
print(
    f"Oltre 12 mesi: {older_repos} repository "
    f"({percentage:.2f}%), prima del {twelve_months_cutoff.date()}"
)
