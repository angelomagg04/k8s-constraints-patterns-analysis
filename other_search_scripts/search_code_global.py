import csv
import json
import os
from pathlib import Path
import re
import sys
import time
# from datetime import datetime, timezone
from pathlib import Path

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

if len(sys.argv) < 2:
    raise SystemExit(
        "Uso: python search_code.py <keyword> [<keyword> ...]"
    )

SEARCH_QUERY = " ".join(sys.argv[1:]).strip()
FILE_KEY = re.sub(r"[^a-zA-Z0-9_-]+", "_", SEARCH_QUERY).strip("_")
BASE_DIR = Path(__file__).resolve().parent
SEARCH_DIR = BASE_DIR / FILE_KEY
SEARCH_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_CSV = SEARCH_DIR / f"candidates_repos_{FILE_KEY}.csv"
# METADATA_FILE = "candidates_repos_affinity_metadata.json"
STATE_FILE = SEARCH_DIR / "search_state.json"
MAX_RESULTS = 10000


def load_known_repositories():
    """Carica i repository già salvati per evitare duplicati tra più esecuzioni."""
    if not os.path.exists(OUTPUT_CSV):
        return set()

    try:
        df_existing = pd.read_csv(
            OUTPUT_CSV, on_bad_lines="skip", engine="python"
        )
        known_repos = set(df_existing["full_name"].dropna().tolist())
        print(f"File CSV trovato: {len(known_repos)} repository già indicizzate.")
        return known_repos
    except Exception as error:
        print(f"Inizializzazione con set vuoto ({error}).")
        return set()


def load_state():
    """Carica il checkpoint della ricerca."""
    if not os.path.exists(STATE_FILE):
        return {"completed": False}

    try:
        with open(STATE_FILE, "r", encoding="utf-8") as state_file:
            state = json.load(state_file)
        print(f"Stato checkpoint: ricerca completata = {state.get('completed', False)}.")
        return state
    except Exception as error:
        print(f"Checkpoint non leggibile, ripartenza da zero ({error}).")
        return {"completed": False}


# Raccolta metadati query temporaneamente disabilitata.
# def load_metadata():
#     """Carica i metadati persistenti associati al dataset."""
#     ...
#
# def save_metadata(metadata):
#     """Salva il log delle query e i conteggi del dataset."""
#     ...


def save_batch(batch_data):
    """Salva le nuove righe su CSV con quoting sicuro dei testi."""
    if not batch_data:
        return

    df_batch = pd.DataFrame(batch_data)
    if "description" in df_batch.columns:
        df_batch["description"] = (
            df_batch["description"].fillna("").str.replace("\r", " ").str.replace("\n", " ")
        )

    write_mode = "a" if os.path.exists(OUTPUT_CSV) else "w"
    df_batch.to_csv(
        OUTPUT_CSV,
        mode=write_mode,
        header=write_mode == "w",
        index=False,
        quoting=csv.QUOTE_NONNUMERIC,
        encoding="utf-8",
    )


def save_state(total_results=None):
    with open(STATE_FILE, "w", encoding="utf-8") as state_file:
        json.dump(
            {
                "completed": True,
                "query": SEARCH_QUERY,
                "total_results": total_results,
            },
            state_file,
            indent=2,
        )


known_repos = load_known_repositories()
state = load_state()
# metadata = load_metadata()

if state.get("completed"):
    print(f"La ricerca '{SEARCH_QUERY}' è già stata completata.")
    if state.get("total_results") is not None:
        print(f"Risultati totali trovati da GitHub: {state['total_results']}")
else:
    new_in_batch = []
    stop_script = False
    # Raccolta metadati query temporaneamente disabilitata.

    print(f"\n[Code search] Query: '{SEARCH_QUERY}'")

    try:
        # PyGithub mappa questa chiamata all'endpoint GitHub /search/code.
        results = gh.search_code(query=SEARCH_QUERY)
        total_results = results.totalCount
        print(f"Risultati totali trovati da GitHub: {total_results}")

        for index, code_result in enumerate(results):
            if index >= MAX_RESULTS:
                print(f"Raggiunto il limite locale di {MAX_RESULTS} risultati.")
                break

            repo = code_result.repository
            repo_name = repo.full_name

            if repo_name in known_repos:
                continue

            try:
                topics_list = repo.get_topics()
            except Exception as error:
                print(f"Impossibile leggere i topic di {repo_name}: {error}")
                topics_list = []

            new_in_batch.append(
                {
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
                    "matched_keyword": SEARCH_QUERY,
                    "matched_file": code_result.path,
                }
            )
            known_repos.add(repo_name)

            if len(new_in_batch) % 25 == 0:
                print(
                    f"  -> Estratte {len(new_in_batch)} repo "
                    f"(Totale unico: {len(known_repos)})"
                )

            time.sleep(0.05)

        save_batch(new_in_batch)
        save_state(total_results)
        print(f"Ricerca completata: {len(new_in_batch)} nuove repository salvate.")

    except KeyboardInterrupt:
        print("\n[STOP] Interruzione manuale (Ctrl+C) rilevata.")
        if new_in_batch:
            save_batch(new_in_batch)
            print(f"Salvate {len(new_in_batch)} repository dell'ultimo lotto.")
        stop_script = True

    except RateLimitExceededException:
        print("\n[LIMITE RAGGIUNTO] Rate limit API esaurito.")
        if new_in_batch:
            save_batch(new_in_batch)
        stop_script = True

    except Exception as error:
        print(f"Errore durante la ricerca code '{SEARCH_QUERY}': {error}")
        if new_in_batch:
            save_batch(new_in_batch)
        stop_script = True

    if stop_script:
        print("La ricerca non è stata marcata come completata: riesegui lo script per riprendere.")

print(f"\nRaccolta conclusa! Totale repository uniche memorizzate: {len(known_repos)}")
