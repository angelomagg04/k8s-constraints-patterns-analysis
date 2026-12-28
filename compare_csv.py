import argparse
import csv
import re
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd


URL_COLUMNS = ("html_url", "url", "clone_url")


def detect_separator(path):
    """Rileva il separatore usato dal CSV."""
    with path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        sample = csv_file.read(8192)

    header = next(
        (line for line in sample.splitlines() if line.strip()),
        "",
    )
    comma_count = header.count(",")
    semicolon_count = header.count(";")
    if semicolon_count > comma_count:
        return ";"
    if comma_count > semicolon_count:
        return ","

    try:
        return csv.Sniffer().sniff(sample, delimiters=",;").delimiter
    except csv.Error:
        return ","


def normalize_repository_url(value):
    """Converte URL diversi della stessa repository in una chiave comune."""
    value = str(value).strip().lower()
    if not value or value == "nan":
        return None

    if not value.startswith(("http://", "https://")):
        value = f"https://github.com/{value}"

    parsed = urlparse(value)
    repository = parsed.path.strip("/").removesuffix(".git")
    repository = re.sub(r"/+", "/", repository)
    return repository or None


def load_urls(path):
    """Carica gli URL e restituisce anche la colonna utilizzata."""
    separator = detect_separator(path)
    dataframe = pd.read_csv(path, sep=separator, skipinitialspace=True)
    column = next((name for name in URL_COLUMNS if name in dataframe.columns), None)

    if column is None:
        available_columns = ", ".join(str(name) for name in dataframe.columns)
        raise ValueError(
            f"Nessuna colonna URL trovata in '{path}'. "
            f"Colonne disponibili: {available_columns}"
        )

    urls = {}
    for value in dataframe[column].dropna():
        normalized = normalize_repository_url(value)
        if normalized:
            urls[normalized] = f"https://github.com/{normalized}"

    return urls, column


parser = argparse.ArgumentParser(
    description="Confronta due CSV e trova le repository presenti in entrambi."
)
parser.add_argument("first_csv", help="Percorso del primo CSV.")
parser.add_argument("second_csv", help="Percorso del secondo CSV.")
args = parser.parse_args()

first_path = Path(args.first_csv)
second_path = Path(args.second_csv)

first_urls, first_column = load_urls(first_path)
second_urls, second_column = load_urls(second_path)
common_urls = sorted(set(first_urls) & set(second_urls))

output_path = first_path.with_name(
    f"common_{first_path.stem}_{second_path.stem}.csv"
)
common_rows = [
    {
        "repository_url": first_urls[url],
        "source_1": str(first_path),
        "source_2": str(second_path),
    }
    for url in common_urls
]
pd.DataFrame(common_rows).to_csv(
    output_path,
    index=False,
    quoting=csv.QUOTE_NONNUMERIC,
    encoding="utf-8",
)

print(f"Repository nel primo file: {len(first_urls)}")
print(f"Repository nel secondo file: {len(second_urls)}")
print(f"Repository comuni: {len(common_urls)}")
print(f"Colonna URL nel primo file: {first_column}")
print(f"Colonna URL nel secondo file: {second_column}")
print(f"Risultato salvato in '{output_path}'.")
