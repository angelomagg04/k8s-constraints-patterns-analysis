import argparse
import csv
import sys
from pathlib import Path
from urllib.parse import urlparse

from github import Auth, Github
from github.GithubException import RateLimitExceededException

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from key_config import get_secret


REPOSITORY_COLUMNS = (
    "full_name",
    "repository",
    "repository_url",
    "html_url",
    "clone_url",
    "url",
)
TOKEN_PATH = PROJECT_ROOT / "keys" / "token.txt"

# CONFIGURAZIONE ESECUZIONE
START_ROW = 1
APPEND = True

def detect_separator(path):
    """Rileva il separatore più probabile del CSV."""
    with path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        sample = csv_file.read(8192)

    try:
        return csv.Sniffer().sniff(sample, delimiters=",;").delimiter
    except csv.Error:
        return ","


def normalize_repository(value):
    """Restituisce il nome GitHub owner/repository da un nome o da un URL."""
    text = str(value).strip()
    if not text or text.lower() == "nan":
        return None

    if not text.startswith(("http://", "https://")):
        text = f"https://github.com/{text}"

    parsed = urlparse(text)
    repository = parsed.path.strip("/").removesuffix(".git")
    parts = [part for part in repository.split("/") if part]
    if len(parts) != 2:
        return None

    return "/".join(parts)


def load_repositories(path, start_row=1):
    """Carica le righe del dataset e il nome della colonna repository usata."""
    separator = detect_separator(path)
    with path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(
            csv_file,
            delimiter=separator,
            restkey="_extra_fields",
            restval="",
        )
        if not reader.fieldnames:
            raise ValueError(f"Il CSV '{path}' non contiene un'intestazione.")

        reader.fieldnames = [
            field.strip() if field is not None else field
            for field in reader.fieldnames
        ]
        column = next(
            (name for name in REPOSITORY_COLUMNS if name in reader.fieldnames),
            None,
        )
        if column is None:
            available = ", ".join(reader.fieldnames)
            raise ValueError(
                "Nessuna colonna repository trovata. "
                f"Usare una tra {', '.join(REPOSITORY_COLUMNS)}. "
                f"Colonne disponibili: {available}"
            )

        rows = []
        seen = set()
        for data_row, row in enumerate(reader, start=1):
            row_number = data_row + 1
            if data_row < start_row:
                continue

            extra_fields = row.get("_extra_fields", [])
            if extra_fields:
                print(
                    f"[AVVISO] Riga {row_number}: colonne CSV in eccesso, "
                    "ignorata.",
                    file=sys.stderr,
                )
                continue

            full_name = normalize_repository(row.get(column, ""))
            if not full_name:
                full_name = normalize_repository(row.get("github_url", ""))
            if not full_name:
                print(
                    f"[AVVISO] Riga {row_number}: repository non valida, ignorata.",
                    file=sys.stderr,
                )
                continue

            if full_name in seen:
                continue

            seen.add(full_name)
            rows.append((full_name, row))

    return rows, column


def load_existing_repositories(path):
    """Carica i full_name già presenti nell'output per evitare duplicati."""
    if not path.is_file() or path.stat().st_size == 0:
        return set()

    with path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if not reader.fieldnames:
            raise ValueError(f"Il CSV '{path}' non contiene un'intestazione.")
        if "full_name" not in reader.fieldnames:
            raise ValueError(
                f"Il CSV di output '{path}' non contiene la colonna 'full_name'."
            )

        return {
            row["full_name"].strip()
            for row in reader
            if row.get("full_name", "").strip()
        }


def search_dataset(input_path, keywords, output_path, token, start_row=1, append=False):
    repositories, repository_column = load_repositories(input_path, start_row)
    github = Github(auth=Auth.Token(token))
    output_rows = []
    saved_repositories = load_existing_repositories(output_path) if append else set()
    errors = []
    rate_limit_hit = False

    print(
        f"Repository uniche: {len(repositories)} | "
        f"Keyword: {len(keywords)} | Colonna: {repository_column} | "
        f"Riga iniziale: {start_row}"
    )

    interrupted = False
    try:
        for repository_index, (full_name, source_row) in enumerate(repositories, start=1):
            if full_name in saved_repositories:
                print(
                    f"[{repository_index}/{len(repositories)}] "
                    f"{full_name} già presente nell'output, ignorata."
                )
                continue

            for keyword in keywords:
                query = f"{keyword} repo:{full_name}"
                print(
                    f"[{repository_index}/{len(repositories)}] "
                    f"'{keyword}' in {full_name}"
                )

                try:
                    results = github.search_code(query=query)
                    match_count = 0
                    for result in results:
                        if full_name in saved_repositories:
                            continue

                        output_row = dict(source_row)
                        output_row.update(
                            {
                                "full_name": full_name,
                                "keyword": keyword,
                                "matched_file": result.path,
                                "matched_url": result.html_url,
                                "matched_sha": result.sha,
                                "match_score": result.score,
                            }
                        )
                        output_rows.append(output_row)
                        saved_repositories.add(full_name)
                        match_count += 1

                    print(f"  -> {match_count} match")
                except RateLimitExceededException as error:
                    errors.append(f"{query}: rate limit GitHub esaurito ({error})")
                    print(f"[ERRORE] {errors[-1]}", file=sys.stderr)
                    rate_limit_hit = True
                    break
                except Exception as error:
                    errors.append(f"{query}: {error}")
                    print(f"[ERRORE] {errors[-1]}", file=sys.stderr)

            if rate_limit_hit:
                break
    except KeyboardInterrupt:
        interrupted = True
        print(
            "\n[STOP] Interruzione da tastiera rilevata. "
            "Salvataggio dei risultati raccolti...",
            file=sys.stderr,
        )

    source_fieldnames = list(repositories[0][1].keys()) if repositories else []
    fieldnames = list(
        dict.fromkeys(
            [
                *source_fieldnames,
                "full_name",
                "keyword",
                "matched_file",
                "matched_url",
                "matched_sha",
                "match_score",
            ]
        )
    )
    output_exists = output_path.is_file() and output_path.stat().st_size > 0
    if append and output_exists:
        with output_path.open("r", encoding="utf-8-sig", newline="") as csv_file:
            existing_fieldnames = csv.DictReader(csv_file).fieldnames or []
        fieldnames = list(dict.fromkeys([*existing_fieldnames, *fieldnames]))

    write_mode = "a" if append and output_exists else "w"
    with output_path.open(write_mode, encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=fieldnames,
            quoting=csv.QUOTE_NONNUMERIC,
            extrasaction="ignore",
        )
        if write_mode == "w":
            writer.writeheader()
        writer.writerows(output_rows)

    action = "aggiunti" if append else "salvati"
    if interrupted:
        action = f"{action} prima dell'interruzione"
    print(f"\nRisultati {action} in '{output_path}': {len(output_rows)} match.")
    if errors:
        print(f"Query con errore: {len(errors)}. Controllare gli avvisi sopra.", file=sys.stderr)
    if interrupted:
        return 130
    return 1 if errors else 0


def load_github_token():
    """Legge il token dall'ambiente o dal file locale."""
    try:
        return get_secret("GITHUB_TOKEN", "token.txt")
    except RuntimeError as error:
        raise SystemExit(
            f"Token GitHub non disponibile tramite .env o '{TOKEN_PATH}': {error}"
        ) from error


def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "Cerca keyword nelle repository elencate in un dataset CSV "
            "tramite GitHub code search."
        )
    )
    parser.add_argument("input_csv", type=Path, help="CSV contenente le repository.")
    parser.add_argument(
        "keywords",
        nargs="+",
        help=(
            "Una o più keyword GitHub da cercare. "
            "Racchiudere tra virgolette quelle con spazi."
        ),
    )
    return parser.parse_args()


def main():
    args = parse_args()
    if not args.input_csv.is_file():
        raise SystemExit(f"File CSV non trovato: '{args.input_csv}'")
    if START_ROW < 1:
        raise SystemExit("START_ROW deve essere maggiore o uguale a 1.")

    token = load_github_token()
    output_path = args.input_csv.with_name(
        f"{args.input_csv.stem}_code_search.csv"
    )

    try:
        return search_dataset(
            args.input_csv,
            args.keywords,
            output_path,
            token,
            start_row=START_ROW,
            append=APPEND,
        )
    except (OSError, ValueError) as error:
        raise SystemExit(f"Errore: {error}") from error


if __name__ == "__main__":
    raise SystemExit(main())
