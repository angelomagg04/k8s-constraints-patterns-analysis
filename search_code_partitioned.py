import argparse
import csv
import json
import re
import time
from pathlib import Path

import pandas as pd
from github import Auth, Github, RateLimitExceededException
from github.GithubException import GithubException

from key_config import get_secret

TOKEN_PATH = Path(__file__).resolve().parent / "keys" / "token.txt"
MAX_RESULTS_PER_QUERY = 1000
MAX_TIMEOUT_RETRIES = 5
TIMEOUT_RETRY_DELAYS = (10, 30, 60, 120, 300)
CODE_FILE_SIZE_RANGES = (
    "0..4095",
    "4096..16383",
    "16384..65535",
    "65536..131071",
    "131072..196607",
    "196608..262143",
    "262144..294911",
    "294912..327679",
    "327680..360447",
    "360448..393216",
)


def range_bounds(size_range):
    """Restituisce gli estremi numerici di un intervallo di dimensioni."""
    try:
        start, end = (int(value) for value in size_range.split("..", 1))
    except (TypeError, ValueError) as error:
        raise ValueError(f"Intervallo non valido: {size_range!r}") from error
    if start < 0 or end < start:
        raise ValueError(f"Intervallo non valido: {size_range!r}")
    return start, end


def split_size_range(size_range):
    """Divide un intervallo in due parti contigue senza sovrapposizioni."""
    start, end = range_bounds(size_range)
    if start == end:
        raise ValueError(f"Impossibile dividere l'intervallo {size_range!r}.")
    midpoint = (start + end) // 2
    return f"{start}..{midpoint}", f"{midpoint + 1}..{end}"


def range_sort_key(size_range):
    return range_bounds(size_range)


def print_progress(label, processed, total, unique_count, started_at):
    """Mostra il progresso senza dipendenze esterne."""
    elapsed = time.monotonic() - started_at
    percentage = (processed / total * 100) if total else 100
    print(
        f"  -> {label}: {processed}/{total} ({percentage:.1f}%) | "
        f"nuove/uniche: {unique_count} | tempo: {elapsed:.0f}s",
        flush=True,
    )


def load_github_token():
    """Legge il token dall'ambiente o dal file locale."""
    try:
        return get_secret("GITHUB_TOKEN", "token.txt")
    except RuntimeError as error:
        raise SystemExit(
            f"Token GitHub non disponibile tramite .env o '{TOKEN_PATH}': {error}"
        ) from error


def save_batch(output_csv, batch_data):
    """Aggiunge nuove repository al CSV, mantenendo il testo compatibile."""
    if not batch_data:
        return

    frame = pd.DataFrame(batch_data)
    if "description" in frame.columns:
        frame["description"] = (
            frame["description"]
            .fillna("")
            .str.replace("\r", " ", regex=False)
            .str.replace("\n", " ", regex=False)
        )

    write_mode = "a" if output_csv.exists() else "w"
    frame.to_csv(
        output_csv,
        mode=write_mode,
        header=write_mode == "w",
        index=False,
        quoting=csv.QUOTE_NONNUMERIC,
        encoding="utf-8",
    )


def load_known_repositories(output_csv):
    if not output_csv.exists():
        return set()

    try:
        frame = pd.read_csv(output_csv, on_bad_lines="skip", engine="python")
        known = set(frame["full_name"].dropna().tolist())
        print(f"CSV trovato: {len(known)} repository già indicizzate.")
        return known
    except (OSError, KeyError, pd.errors.ParserError) as error:
        raise SystemExit(f"CSV esistente non leggibile: {error}") from error


def load_state(state_file):
    if not state_file.exists():
        return {"completed_ranges": [], "results_found": {}}

    try:
        with state_file.open("r", encoding="utf-8") as handle:
            state = json.load(handle)
    except (OSError, json.JSONDecodeError) as error:
        raise SystemExit(f"Checkpoint non leggibile: {error}") from error

    completed_ranges = state.get("completed_ranges", [])
    if not isinstance(completed_ranges, list):
        raise SystemExit("Il checkpoint contiene intervalli non validi.")
    results_found = state.get("results_found", {})
    if not isinstance(results_found, dict):
        raise SystemExit("Il checkpoint contiene conteggi non validi.")
    if any(
        not isinstance(value, int) or isinstance(value, bool) or value < 0
        for value in results_found.values()
    ):
        raise SystemExit("Il checkpoint contiene conteggi risultati non validi.")
    return {
        "completed_ranges": completed_ranges,
        "results_found": results_found,
    }


def save_state(state_file, query, completed_ranges, results_found):
    final_results = {
        size_range: total_count
        for size_range, total_count in results_found.items()
        if total_count < MAX_RESULTS_PER_QUERY
    }
    final_ranges = {
        size_range
        for size_range in completed_ranges
        if size_range in final_results
    }
    state_file.write_text(
        json.dumps(
            {
                "query": query,
                "completed_ranges": sorted(final_ranges, key=range_sort_key),
                "results_found": dict(
                    sorted(final_results.items(), key=lambda item: range_sort_key(item[0]))
                ),
            },
            indent=2,
        ),
        encoding="utf-8",
    )


def repository_row(repo, code_result, search_query, size_range):
    try:
        topics = repo.get_topics()
    except Exception as error:
        print(f"Impossibile leggere i topic di {repo.full_name}: {error}")
        topics = []

    return {
        "full_name": repo.full_name,
        "html_url": repo.html_url,
        "clone_url": repo.clone_url,
        "stars": int(repo.stargazers_count),
        "forks": int(repo.forks_count),
        "size": int(repo.size),
        "topics": str(topics),
        "description": repo.description or "",
        "created_at": str(repo.created_at),
        "pushed_at": str(repo.pushed_at),
        "matched_keyword": search_query,
        "matched_file": code_result.path,
        "size_range": size_range,
    }


def search_file_sizes(
    gh, search_query, size_range, known_repositories, on_results_found
):
    query = (
        f"{search_query} size:{size_range} extension:yaml OR "
        f"{search_query} size:{size_range} extension:yml"
    )
    print(f"\n[Code search] Query: '{query}'")
    results = gh.search_code(query=query)
    total_results = min(results.totalCount, MAX_RESULTS_PER_QUERY)
    print(
        f"Risultati trovati: {results.totalCount} "
        f"(elaborazione massima: {total_results})"
    )
    if results.totalCount >= MAX_RESULTS_PER_QUERY:
        print(
            f"Intervallo da dividere: raggiunto il limite di "
            f"{MAX_RESULTS_PER_QUERY} risultati."
        )
        return [], True

    on_results_found(size_range, results.totalCount)
    rows = []
    started_at = time.monotonic()
    for index, code_result in enumerate(results):
        if index >= MAX_RESULTS_PER_QUERY:
            print(f"Raggiunto il limite API di {MAX_RESULTS_PER_QUERY} risultati.")
            break

        repo = code_result.repository
        if repo.full_name not in known_repositories:
            rows.append(
                repository_row(
                    repo, code_result, search_query, size_range
                )
            )
            known_repositories.add(repo.full_name)

        processed = index + 1
        if processed == total_results or processed % 25 == 0:
            print_progress(
                "file",
                processed,
                total_results,
                len(rows),
                started_at,
            )
    return rows, False


def process_range(
    gh,
    search_query,
    size_range,
    known_repositories,
    completed_ranges,
    results_found,
    output_csv,
    state_file,
    total_ranges,
):
    """Elabora un intervallo, dividendolo quando raggiunge il limite API."""
    pending_ranges = [size_range]

    while pending_ranges:
        current_range = pending_ranges.pop()
        previous_count = results_found.get(current_range)

        if previous_count is not None and previous_count >= MAX_RESULTS_PER_QUERY:
            completed_ranges.discard(current_range)
            results_found.pop(current_range, None)
            save_state(state_file, search_query, completed_ranges, results_found)

        if current_range in completed_ranges:
            found = results_found.get(current_range, "conteggio non disponibile")
            print(
                f"Intervallo {current_range} già completato, ignorato. "
                f"Risultati trovati: {found}."
            )
            continue

        if previous_count is not None and previous_count >= MAX_RESULTS_PER_QUERY:
            split_ranges = split_size_range(current_range)
            print(
                f"Intervallo {current_range} già noto come saturo: "
                f"diviso in {split_ranges[0]} e {split_ranges[1]}."
            )
            pending_ranges.extend(reversed(split_ranges))
            continue

        try:
            print(
                f"\n[Intervallo {current_range}] "
                f"(intervalli iniziali: {total_ranges})"
            )
            known_before_attempt = known_repositories.copy()
            for attempt in range(MAX_TIMEOUT_RETRIES + 1):
                try:
                    rows, saturated = search_file_sizes(
                        gh,
                        search_query,
                        current_range,
                        known_repositories,
                        lambda current, count: record_results_found(
                            state_file,
                            search_query,
                            completed_ranges,
                            results_found,
                            current,
                            count,
                        ),
                    )
                    break
                except GithubException as error:
                    if error.status != 408 or attempt >= MAX_TIMEOUT_RETRIES:
                        raise

                    known_repositories.clear()
                    known_repositories.update(known_before_attempt)
                    delay = TIMEOUT_RETRY_DELAYS[
                        min(attempt, len(TIMEOUT_RETRY_DELAYS) - 1)
                    ]
                    print(
                        f"Timeout GitHub sull'intervallo {current_range}. "
                        f"Nuovo tentativo tra {delay} secondi "
                        f"({attempt + 1}/{MAX_TIMEOUT_RETRIES}).",
                        flush=True,
                    )
                    time.sleep(delay)
            if saturated:
                split_ranges = split_size_range(current_range)
                results_found.pop(current_range, None)
                completed_ranges.discard(current_range)
                save_state(state_file, search_query, completed_ranges, results_found)
                print(
                    f"Intervallo {current_range} diviso in "
                    f"{split_ranges[0]} e {split_ranges[1]}."
                )
                pending_ranges.extend(reversed(split_ranges))
                continue

            save_batch(output_csv, rows)
            completed_ranges.add(current_range)
            save_state(state_file, search_query, completed_ranges, results_found)
            print(f"Intervallo completato: {len(rows)} nuove repository.")
        except ValueError:
            raise
        except KeyboardInterrupt:
            print("\n[STOP] Interruzione manuale rilevata.")
            return False
        except RateLimitExceededException:
            print("\n[LIMITE RAGGIUNTO] Rate limit API esaurito.")
            return False
        except Exception as error:
            print(f"Errore nell'intervallo {current_range}: {error}")
            return False

    return True


def record_results_found(
    state_file, query, completed_ranges, results_found, size_range, total_count
):
    if total_count >= MAX_RESULTS_PER_QUERY:
        return
    results_found[size_range] = total_count
    save_state(state_file, query, completed_ranges, results_found)


def main():
    parser = argparse.ArgumentParser(
        description="Esegue Code Search GitHub suddivisa per dimensione."
    )
    parser.add_argument("keywords", nargs="+", help="Keyword o query da cercare.")
    args = parser.parse_args()

    search_query = " ".join(args.keywords).strip()
    file_key = re.sub(r"[^a-zA-Z0-9_-]+", "_", search_query).strip("_")
    output_dir = Path(__file__).resolve().parent / f"{file_key} - sizestamps"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_csv = output_dir / f"candidates_repos_{file_key}.csv"
    state_file = output_dir / "search_state.json"

    ranges = CODE_FILE_SIZE_RANGES
    known_repositories = load_known_repositories(output_csv)
    state = load_state(state_file)
    completed_ranges = set(state["completed_ranges"])
    results_found = state["results_found"]
    gh = Github(auth=Auth.Token(load_github_token()))

    print(f"\n[Code search partitioned] Query: '{search_query}'")
    print("Modalità: dimensione file")

    total_ranges = len(ranges)
    for range_index, size_range in enumerate(ranges, start=1):
        if not process_range(
            gh,
            search_query,
            size_range,
            known_repositories,
            completed_ranges,
            results_found,
            output_csv,
            state_file,
            total_ranges,
        ):
            break

    print(
        f"\nRaccolta conclusa! Repository uniche memorizzate: "
        f"{len(known_repositories)}"
    )


if __name__ == "__main__":
    main()

