import argparse
import ast
import csv
import io
from pathlib import Path

import pandas as pd

# 1. Parole chiave didattiche da Wonderless (Sezione II-B)
EDUCATIONAL_KEYWORDS = {
    "example", "demo", "tutorial", "playground", "learn",
    "teach", "exercise", "course", "practice", "template",
    "sample", "workshop", "lecture", "study", "homework", "assignment"
}

# 2. Organizzazioni ufficiali da escludere (bias)
OFFICIAL_ORGS = {
    "kubernetes", "kubernetes-sigs", "kubernetes-csi", "helm"
}

# Parametri di filtraggio
MIN_SIZE_KB = 0.5  
MIN_STARS = 10  
MIN_LIFETIME_DAYS = 365   
MAX_MONTHS_SINCE_PUSH = 2  

parser = argparse.ArgumentParser(
    description="Filtra un dataset CSV di repository Kubernetes."
)
parser.add_argument("input_csv", help="Percorso del file CSV di input.")
args = parser.parse_args()

if MAX_MONTHS_SINCE_PUSH is not None and MAX_MONTHS_SINCE_PUSH <= 0:
    raise ValueError("MAX_MONTHS_SINCE_PUSH deve essere maggiore di zero.")

input_path = Path(args.input_csv)
output_path = input_path.with_name(f"{input_path.stem}_filtered.csv")

df = pd.read_csv(input_path)
initial_count = len(df)
print(f"Dataset iniziale: {initial_count} repository.\n")

push_cutoff = None
if MAX_MONTHS_SINCE_PUSH is not None:
    push_cutoff = (
        pd.Timestamp.now(tz="UTC")
        - pd.DateOffset(months=MAX_MONTHS_SINCE_PUSH)
    )

# Contatori per le metriche a imbuto
dropped_bias = 0
dropped_empty = 0
dropped_stars = 0
dropped_educational = 0
dropped_stability = 0
dropped_push_age = 0

filtered_repos = []

for idx, row in df.iterrows():
    full_name = str(row["full_name"])
    owner = full_name.split("/")[0].lower() if "/" in full_name else ""
    description = str(row["description"]).lower()
    
    # 1. Filtro Bias Organizzazioni Ufficiali
    if owner in OFFICIAL_ORGS:
        dropped_bias += 1
        continue

    # 2. Filtro Dimensione Minima (Non-empty projects)
    repo_size = row.get("size", None)
    if repo_size is not None and pd.notna(repo_size):
        if float(repo_size) < MIN_SIZE_KB:
            dropped_empty += 1
            continue

    # 3. Filtro Numero Minimo di Stelle
    stars = row.get("stars", 0)
    if pd.isna(stars) or int(stars) < MIN_STARS:
        dropped_stars += 1
        continue

    # 4. Filtro Didattico / Educational
    topics_raw = row.get("topics", "")
    if isinstance(topics_raw, str) and topics_raw.startswith("["):
        try:
            topics = [str(t).lower() for t in ast.literal_eval(topics_raw)]
        except Exception:
            topics = []
    elif isinstance(topics_raw, list):
        topics = [str(t).lower() for t in topics_raw]
    else:
        topics = []

    all_text = f"{description} {' '.join(topics)}"
    if any(keyword in all_text for keyword in EDUCATIONAL_KEYWORDS):
        dropped_educational += 1
        continue

    # 5. Filtro Stabilità Temporale (Lifetime)
    created_at = pd.to_datetime(row["created_at"], utc=True)
    pushed_at = pd.to_datetime(row["pushed_at"], utc=True)

    if push_cutoff is not None and (
        pd.isna(pushed_at) or pushed_at < push_cutoff
    ):
        dropped_push_age += 1
        continue

    lifetime_days = (pushed_at - created_at).days
    
    if lifetime_days < MIN_LIFETIME_DAYS:
        dropped_stability += 1
        continue

    # Repository idonea
    row_dict = row.to_dict()
    row_dict["lifetime_days"] = lifetime_days
    filtered_repos.append(row_dict)

df_filtered = pd.DataFrame(filtered_repos)


def csv_field(value):
    buffer = io.StringIO()
    csv.writer(
        buffer,
        delimiter=";",
        quoting=csv.QUOTE_MINIMAL,
        lineterminator="",
    ).writerow([value])
    return buffer.getvalue()


with output_path.open("w", encoding="utf-8", newline="") as csv_file:
    csv_file.write("; ".join(str(column) for column in df_filtered.columns) + "\n")
    for row in df_filtered.itertuples(index=False, name=None):
        csv_file.write("; ".join(csv_field(value) for value in row) + "\n")

print("=== RIEPILOGO FILTRAGGIO (WONDERLESS PIPELINE) ===")
print(f"Candidati iniziali: \t{initial_count}")
print(f"- Scartate per bias/ufficiali: \t\t{dropped_bias}")
print(f"- Scartate perché vuote/piccole: \t{dropped_empty}")
print(f"- Scartate per poche stelle (min {MIN_STARS}): \t{dropped_stars}")
print(f"- Scartate per scopo didattico: \t{dropped_educational}")
print(f"- Scartate per lifetime (min {MIN_LIFETIME_DAYS}): \t{dropped_stability}")
if MAX_MONTHS_SINCE_PUSH is not None:
    print(
        f"- Scartate per push non recenti"
        f"({MAX_MONTHS_SINCE_PUSH} mesi):{dropped_push_age}"
    )
print(f"--------------------------------------------------")
percentage = len(df_filtered) / initial_count * 100 if initial_count else 0
print(f"Repository finali valide: \t\t{len(df_filtered)} ({percentage:.1f}%)")
print(f"Salvate in '{output_path}'")