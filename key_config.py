"""Load project credentials from the root .env file."""

from __future__ import annotations

import os
import re
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent
KEYS_DIR = PROJECT_DIR / "keys"
ENV_FILE = PROJECT_DIR / ".env"
LEGACY_ENV_FILE = KEYS_DIR / ".env"
ENV_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _read_env_file(path: Path) -> None:
    if not path.is_file():
        return
    with path.open("r", encoding="utf-8-sig") as env_file:
        for line_number, raw_line in enumerate(env_file, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[7:].lstrip()
            name, separator, raw_value = line.partition("=")
            name = name.strip()
            if not separator or not ENV_NAME.fullmatch(name):
                raise ValueError(f"Riga .env non valida ({path}:{line_number})")
            value = raw_value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
                value = value[1:-1]
            if not os.environ.get(name, "").strip():
                os.environ[name] = value


def load_env() -> None:
    _read_env_file(ENV_FILE)
    _read_env_file(LEGACY_ENV_FILE)


def get_secret(environment_name: str, fallback_filename: str | None = None) -> str:
    load_env()
    value = os.environ.get(environment_name, "").strip()
    if value:
        return value

    if fallback_filename:
        key_path = KEYS_DIR / fallback_filename
        try:
            value = key_path.read_text(encoding="utf-8-sig").strip()
        except OSError as error:
            raise RuntimeError(
                f"Credenziale non trovata: imposta {environment_name} in {ENV_FILE} "
                f"oppure verifica {key_path}"
            ) from error
        if value:
            return value
        raise RuntimeError(f"Credenziale vuota: {key_path} (variabile: {environment_name})")

    raise RuntimeError(f"Variabile {environment_name} non impostata in {ENV_FILE} né nell'ambiente")
