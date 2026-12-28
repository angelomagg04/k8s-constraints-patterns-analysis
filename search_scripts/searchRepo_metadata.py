import os
import json
import time
import csv
from pathlib import Path
import sys
import pandas as pd
from github import Auth, Github, RateLimitExceededException

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from key_config import get_secret

TOKEN_PATH = PROJECT_ROOT / "keys" / "token.txt"

def load_github_token():
    """Legge il token dall'ambiente o dal file locale."""
    try:
        return get_secret("GITHUB_TOKEN", "token.txt")
    except RuntimeError as error:
        raise SystemExit(
            f"Token GitHub non disponibile tramite .env o '{TOKEN_PATH}': {error}"
        ) from error


GITHUB_TOKEN = load_github_token()
auth = Auth.Token(GITHUB_TOKEN)
gh = Github(auth=auth)

OUTPUT_CSV = "candidates_repos_metadata.csv"
STATE_FILE = "mining_state.json"

TOPICS = [
    "kubernetes",
    "k8s",
    "helm",
    "helm-chart",
    "helm-charts",
    "k8s-manifests",
    "kustomize"
]

DATE_RANGES = [
    "2022-01-01..2022-06-30",
    "2022-07-01..2022-12-31",
    "2023-01-01..2023-06-30",
    "2023-07-01..2023-12-31",
    "2024-01-01..2024-06-30",
    "2024-07-01..2024-12-31",
    "2025-01-01..2025-06-30",
    "2025-07-01..2025-12-31",
    "2026-01-01..2026-10-15"
]

GLOBAL_TARGET = 40000
MAX_PER_WINDOW = 800

# 1. Caricamento storico repository già salvate
if os.path.exists(OUTPUT_CSV):
    try:
        df_existing = pd.read_csv(OUTPUT_CSV, on_bad_lines="skip", engine="python")
        known_repos = set(df_existing["full_name"].dropna().tolist())
        print(f"File CSV trovato: {len(known_repos)} repository già indicizzate.")
    except Exception as e:
        print(f"Inizializzazione con set vuoto ({e}).")
        known_repos = set()
else:
    known_repos = set()

# 2. Caricamento checkpoint di stato
state = {"completed_pairs": []}
if os.path.exists(STATE_FILE):
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            state = json.load(f)
        print(f"Stato checkpoint: {len(state.get('completed_pairs', []))} blocchi già eseguiti.")
    except Exception:
        state = {"completed_pairs": []}

def save_batch(batch_data):
    """Salva le nuove righe su CSV garantendo il quoting sicuro di tutti i testi."""
    if not batch_data:
        return
    df_batch = pd.DataFrame(batch_data)
    
    # Rimuove eventuali a capo interni alle descrizioni per maggiore compatibilità
    if "description" in df_batch.columns:
        df_batch["description"] = df_batch["description"].str.replace("\r", " ").str.replace("\n", " ")

    if not os.path.exists(OUTPUT_CSV):
        df_batch.to_csv(OUTPUT_CSV, index=False, quoting=csv.QUOTE_NONNUMERIC, encoding="utf-8")
    else:
        df_batch.to_csv(OUTPUT_CSV, mode="a", header=False, index=False, quoting=csv.QUOTE_NONNUMERIC, encoding="utf-8")

def update_checkpoint(topic, date_range):
    """Aggiorna la cronologia dei blocchi completati."""
    pair_id = f"{topic}#{date_range}"
    if pair_id not in state["completed_pairs"]:
        state["completed_pairs"].append(pair_id)
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)

stop_script = False

for topic in TOPICS:
    if stop_script or len(known_repos) >= GLOBAL_TARGET:
        break

    for date_range in DATE_RANGES:
        if stop_script or len(known_repos) >= GLOBAL_TARGET:
            break

        pair_id = f"{topic}#{date_range}"
        if pair_id in state["completed_pairs"]:
            continue

        query = f"topic:{topic} fork:false created:{date_range}"
        print(f"\n[Mining] Query: '{query}'")

        new_in_batch = []
        count_window = 0

        try:
            results = gh.search_repositories(query=query, sort="stars", order="desc")

            for repo in results:
                repo_name = repo.full_name

                if repo_name in known_repos:
                    continue

                try:
                    topics_list = repo.get_topics()
                except Exception:
                    topics_list = []

                # Schema a 11 colonne fisse
                new_in_batch.append({
                    "full_name": repo_name,
                    "html_url": repo.html_url,
                    "clone_url": repo.clone_url,
                    "stars": int(repo.stargazers_count),
                    "forks": int(repo.forks_count),
                    "size": int(repo.size),
                    "topics": str(topics_list),
                    "description": repo.description or "",
                    "created_at": str(repo.created_at),
                    "pushed_at": str(repo.pushed_at),
                    "matched_topic": topic
                })

                known_repos.add(repo_name)
                count_window += 1

                if count_window % 25 == 0:
                    print(f"  -> Estratte {count_window} repo (Totale unico: {len(known_repos)})")

                if count_window >= MAX_PER_WINDOW or len(known_repos) >= GLOBAL_TARGET:
                    break

                time.sleep(0.05)

            save_batch(new_in_batch)
            update_checkpoint(topic, date_range)
            print(f"Completato blocco: {len(new_in_batch)} nuove repository salvate.")

        except KeyboardInterrupt:
            print("\n\n[STOP] Interruzione manuale (Ctrl+C) rilevata!")
            if new_in_batch:
                print(f"Salvataggio delle {len(new_in_batch)} repo dell'ultimo lotto in corso...")
                save_batch(new_in_batch)
            print("Dati salvati. Puoi rieseguire lo script per riprendere dal blocco successivo.")
            stop_script = True
            break

        except RateLimitExceededException:
            print("\n[LIMITE RAGGIUNTO] Rate limit API orario esaurito!")
            if new_in_batch:
                save_batch(new_in_batch)
            stop_script = True
            break

        except Exception as e:
            print(f"Errore durante l'intervallo {date_range}: {e}")
            if new_in_batch:
                save_batch(new_in_batch)
            time.sleep(1)

print(f"\nRaccolta conclusa! Totale repository uniche memorizzate: {len(known_repos)}")