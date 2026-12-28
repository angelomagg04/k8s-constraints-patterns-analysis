"""Download matched repository files listed in a CSV from GitHub.

Usage:
    python download_files.py path\\to\\repositories.csv

Set ``GITHUB_TOKEN`` in the project-root ``.env`` file. See ``.env.example``.
The old ``keys/*.txt`` files remain supported as a compatibility fallback.
Files and the append-only JSONL index are kept in ``downloaded_files`` beside
the input CSV unless another output directory is specified.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import http.client
import json
import os
import shutil
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import TextIO

from key_config import get_secret


USER_AGENT = "github-matched-file-downloader/1.0"
CHUNK_SIZE = 64 * 1024


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path, help="CSV file containing full_name and matched_file columns")
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Persistent folder for downloads (default: downloaded_files beside the CSV)",
    )
    parser.add_argument(
        "--index-file",
        type=Path,
        help="Append-only JSONL index (default: <output-dir>/.download_index.jsonl)",
    )
    parser.add_argument("--timeout", type=float, default=30, help="HTTP timeout in seconds (default: 30)")
    parser.add_argument(
        "--delay",
        type=float,
        default=0.2,
        help="Seconds to wait between requests (default: 0.2)",
    )
    return parser.parse_args()


def read_rows(csv_path: Path) -> tuple[list[str], list[dict[str, str | None]]]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        sample = csv_file.read(8192)
        csv_file.seek(0)
        first_line = sample.splitlines()[0] if sample.splitlines() else ""
        delimiter = next(
            (
                candidate
                for candidate in (",", ";", "\t")
                if any(
                    field.strip() == "matched_file"
                    for field in next(csv.reader([first_line], delimiter=candidate), [])
                )
            ),
            None,
        )
        if delimiter is None:
            raise ValueError("CSV header does not contain the required 'matched_file' column")
        reader = csv.DictReader(csv_file, delimiter=delimiter)
        reader.fieldnames = [header.strip() if header else header for header in reader.fieldnames or []]
        headers = reader.fieldnames
        if "matched_file" not in headers:
            raise ValueError("CSV is missing the required 'matched_file' column")
        if "full_name" not in headers and not ({"html_url", "clone_url"} & set(headers)):
            raise ValueError("CSV must contain 'full_name', 'html_url', or 'clone_url' to identify repositories")
        return headers, list(reader)


def repository_name(row: dict[str, str | None]) -> str | None:
    name = (row.get("full_name") or "").strip()
    if name:
        return name.removesuffix(".git")
    for column in ("html_url", "clone_url"):
        url = (row.get(column) or "").strip()
        if url:
            parts = urllib.parse.urlparse(url).path.strip("/").split("/")
            if len(parts) >= 2:
                return "/".join(parts[:2]).removesuffix(".git")
    return None


def validated_parts(repo: str, matched_file: str) -> tuple[str, ...]:
    repo_parts = repo.split("/")
    file_path = PurePosixPath(matched_file)
    if (
        len(repo_parts) != 2
        or any(part in ("", ".", "..") for part in repo_parts)
        or "\\" in repo
    ):
        raise ValueError(f"invalid repository name: {repo!r}")
    if (
        not matched_file
        or "\\" in matched_file
        or file_path.is_absolute()
        or any(part in ("", ".", "..") for part in file_path.parts)
    ):
        raise ValueError(f"invalid matched_file path: {matched_file!r}")
    return (*repo_parts, *file_path.parts)


def flattened_filename(repo: str, matched_file: str) -> str:
    source_name = PurePosixPath(matched_file).name
    suffix = PurePosixPath(source_name).suffix
    stem = source_name[: -len(suffix)] if suffix else source_name
    identity = hashlib.sha256(f"{repo}/{matched_file}".encode("utf-8")).hexdigest()[:10]
    owner, repository = repo.split("/")
    prefix = "__".join(urllib.parse.quote(part, safe="-_.") for part in (owner, repository))
    safe_stem = urllib.parse.quote(stem, safe="-_.")
    safe_suffix = urllib.parse.quote(suffix, safe="-_.")
    return f"{prefix}__{safe_stem}__{identity}{safe_suffix}"


def github_contents_url(repo: str, matched_file: str) -> str:
    repo_path = "/".join(urllib.parse.quote(part, safe="") for part in repo.split("/"))
    file_path = "/".join(urllib.parse.quote(part, safe="") for part in PurePosixPath(matched_file).parts)
    return f"https://api.github.com/repos/{repo_path}/contents/{file_path}"


def write_index(index: TextIO, record: dict[str, object]) -> None:
    index.write(json.dumps(record, ensure_ascii=False) + "\n")
    index.flush()


def make_record(
    repo: str | None,
    matched_file: str | None,
    status: str,
    local_path: Path | None = None,
    http_status: int | None = None,
    message: str | None = None,
) -> dict[str, object]:
    record: dict[str, object] = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "repository": repo,
        "matched_file": matched_file,
        "status": status,
    }
    if local_path is not None:
        record["local_path"] = str(local_path)
    if http_status is not None:
        record["http_status"] = http_status
    if message:
        record["message"] = message
    return record


def download(
    repo: str,
    matched_file: str,
    destination: Path,
    token: str | None,
    timeout: float,
) -> tuple[str, int | None, str | None]:
    headers = {
        "Accept": "application/vnd.github.raw",
        "User-Agent": USER_AGENT,
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = urllib.request.Request(github_contents_url(repo, matched_file), headers=headers)
    temporary_path: Path | None = None
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            destination.parent.mkdir(parents=True, exist_ok=True)
            descriptor, temporary_name = tempfile.mkstemp(
                prefix=f".{destination.name}.",
                suffix=".part",
                dir=destination.parent,
            )
            os.close(descriptor)
            temporary_path = Path(temporary_name)
            with temporary_path.open("wb") as output:
                shutil.copyfileobj(response, output, length=CHUNK_SIZE)
        os.replace(temporary_path, destination)
        return "downloaded", None, None
    except urllib.error.HTTPError as error:
        body = error.read(2048).decode("utf-8", errors="replace")
        limited = error.code == 429 or (
            error.code == 403
            and (
                error.headers.get("X-RateLimit-Remaining") == "0"
                or "rate limit" in body.lower()
            )
        )
        status = "rate_limited" if limited else "http_error"
        message = body.strip() or error.reason
        retry_after = error.headers.get("Retry-After")
        if retry_after:
            message = f"{message} (Retry-After: {retry_after})"
        return status, error.code, message
    except (urllib.error.URLError, http.client.HTTPException, TimeoutError, OSError) as error:
        return "network_error", None, str(error)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def main() -> int:
    args = parse_arguments()
    if args.timeout <= 0 or args.delay < 0:
        print("Error: --timeout must be positive and --delay cannot be negative", file=sys.stderr)
        return 2

    csv_path = args.csv_file.expanduser().resolve()
    try:
        _, rows = read_rows(csv_path)
    except (OSError, csv.Error, ValueError) as error:
        print(f"Error reading CSV: {error}", file=sys.stderr)
        return 2

    try:
        token = get_secret("GITHUB_TOKEN", "token.txt")
    except RuntimeError as error:
        print(f"Error reading GitHub token: {error}", file=sys.stderr)
        return 2

    output_dir = (
        args.output_dir.expanduser().resolve()
        if args.output_dir
        else csv_path.parent / "downloaded_files"
    )
    index_path = args.index_file.expanduser().resolve() if args.index_file else output_dir / ".download_index.jsonl"
    index_path.parent.mkdir(parents=True, exist_ok=True)
    counts = {"downloaded": 0, "skipped_existing": 0, "errors": 0}
    rate_limited = False

    with index_path.open("a", encoding="utf-8", newline="\n") as index:
        for row_number, row in enumerate(rows, start=2):
            repo = repository_name(row)
            matched_file = (row.get("matched_file") or "").strip()
            try:
                if repo is None:
                    raise ValueError("repository name is missing or invalid")
                validated_parts(repo, matched_file)
            except ValueError as error:
                write_index(index, make_record(repo, matched_file or None, "invalid_input", message=str(error)))
                counts["errors"] += 1
                print(f"Row {row_number}: invalid input: {error}", file=sys.stderr)
                continue

            destination = output_dir / flattened_filename(repo, matched_file)
            if destination.is_file():
                write_index(index, make_record(repo, matched_file, "skipped_existing", destination))
                counts["skipped_existing"] += 1
                continue

            status, http_status, message = download(repo, matched_file, destination, token, args.timeout)
            write_index(
                index,
                make_record(repo, matched_file, status, destination if status == "downloaded" else None, http_status, message),
            )
            if status == "downloaded":
                counts["downloaded"] += 1
                print(f"Downloaded {repo}/{matched_file}")
            else:
                counts["errors"] += 1
                print(f"Failed {repo}/{matched_file}: {status} {http_status or ''} {message or ''}".strip(), file=sys.stderr)
                if status == "rate_limited":
                    rate_limited = True
                    break
            if args.delay:
                time.sleep(args.delay)

    print(
        f"Done: {counts['downloaded']} downloaded, {counts['skipped_existing']} already present, "
        f"{counts['errors']} errors. Index: {index_path}"
    )
    return 1 if rate_limited else 0


if __name__ == "__main__":
    raise SystemExit(main())
