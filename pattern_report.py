"""Identify recurring Kubernetes scheduling patterns and generate experimental reports.

Supports both deterministic local analysis (--no-ai, default) and AI-assisted
pattern consolidation and experimental scenario design (--ai), with optional
topic focus (--focus affinity|topology|priority|all).

Examples:
    python gemini_pattern_report.py "topologySpreadConstraints_DoNotSchedule - sizestamps/downloaded_files_analysis" --no-ai --focus topology
    python gemini_pattern_report.py "topologySpreadConstraints_DoNotSchedule - sizestamps/downloaded_files_analysis" --ai --focus affinity
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from key_config import get_secret, load_env

REPORT_VERSION = 1

FOCUS_CHOICES = ("all", "affinity", "topology", "priority")
FOCUS_LABELS = {
    "all": "Tutti i vincoli di scheduling",
    "affinity": "Affinity (nodeAffinity, podAffinity, podAntiAffinity)",
    "topology": "Topology Spread Constraints (topologySpreadConstraints)",
    "priority": "PriorityClass (priorityClassName, PriorityClass)",
}

DEFAULT_FALLBACK_MODELS = (
    "gemini-4-hydrogen,gemini-3.8-flash,gemini-3.7-flash,gemini-3.6-flash,"
    "gemini-3.5-flash,gemini-3.5-flash-lite,gemini-3.1-pro-preview,"
    "gemini-pro-latest,gemini-flash-latest,gemini-flash-lite-latest"
)

TEMPLATE_RE = re.compile(r"(\{\{.*?\}\}|\$\{[A-Za-z0-9_.-]+\}|\$[A-Z][A-Z0-9_]+)")
DOC_EXAMPLE_MARKERS = (
    "antarctica-east1",
    "antarctica-west1",
    "another-node-label-key",
    "another-node-label-value",
    "example.com",
    "somezone",
    "disktype",
    "my-priority-class",
    "super-duper-important",
    "placeholder-priority",
)
HELM_PATH_MARKERS = ("values", "helm", "chart", "release", ".lint")
TEST_PATH_MARKERS = ("test", "fixture", "example", "sample", "demo", "lint", "doc", "notes")


class GeminiModelLimitError(RuntimeError):
    pass


# ---------------------------------------------------------------------------
# CLI & Path Resolution
# ---------------------------------------------------------------------------

def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Genera un report di pattern di scheduling Kubernetes orientato a scenari sperimentali."
    )
    parser.add_argument(
        "input_dir",
        type=Path,
        help="Cartella dei risultati dell'analisi (es. downloaded_files_analysis) o cartella download",
    )
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--no-ai",
        dest="use_ai",
        action="store_false",
        help="Esegue solo aggregazione, normalizzazione e sintesi deterministica locale (default)",
    )
    mode_group.add_argument(
        "--ai",
        dest="use_ai",
        action="store_true",
        help="Usa un LLM per consolidare i pattern e generare scenari sperimentali dettagliati",
    )
    parser.set_defaults(use_ai=False)

    parser.add_argument(
        "--focus",
        "--keyword",
        "--topic",
        dest="focus",
        type=str.lower,
        choices=FOCUS_CHOICES,
        default="all",
        help="Argomento/keyword su cui concentrare analisi e report: all, affinity, topology o priority (default: all)",
    )
    parser.add_argument(
        "--download-index",
        type=Path,
        help="Percorso esplicito di download_index.jsonl (rilevato automaticamente se omesso)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Cartella di destinazione del report (default: cartella di analisi)",
    )
    parser.add_argument(
        "--output-prefix",
        default=None,
        help="Prefisso dei file di output .md e .json (in modalità --ai aggiunge _ai)",
    )
    parser.add_argument(
        "--min-repositories",
        type=int,
        default=2,
        help="Numero minimo di repository uniche per classificare un pattern come ricorrente (default: 2)",
    )

    # Opzioni AI
    parser.add_argument(
        "--provider",
        choices=("gemini", "openai", "ollama"),
        default="gemini",
        help="Provider LLM in modalità --ai (default: gemini)",
    )
    parser.add_argument("--model", help="Modello LLM (default per provider se omesso)")
    parser.add_argument(
        "--fallback-models",
        default=DEFAULT_FALLBACK_MODELS,
        help="Modelli Gemini alternativi in ordine di tentativo, separati da virgola",
    )
    parser.add_argument(
        "--base-url",
        help="Endpoint Ollama o OpenAI-compatible (default: localhost:11434 per Ollama)",
    )
    parser.add_argument(
        "--api-key-file",
        type=Path,
        help="File contenente la chiave API per Gemini/OpenAI (opzionale)",
    )
    parser.add_argument("--timeout", type=float, default=180.0)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--delay", type=float, default=2.0)
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Ignora la cache locale delle sintesi AI",
    )

    args = parser.parse_args()
    if args.min_repositories < 1:
        parser.error("--min-repositories deve essere almeno 1")
    if args.timeout <= 0 or args.retries < 1 or args.delay < 0:
        parser.error("--timeout, --retries o --delay non validi")

    if args.model is None:
        args.model = {
            "ollama": "llama3.1",
            "gemini": "gemini-3.1-flash-lite",
            "openai": "gpt-4o-mini",
        }[args.provider]
    if args.base_url is None:
        args.base_url = {
            "ollama": "http://localhost:11434",
            "openai": "https://api.openai.com/v1",
        }.get(args.provider)

    fallback = [
        item.strip()
        for item in args.fallback_models.split(",")
        if item.strip() and item.strip() != args.model
    ]
    args.fallback_models = list(dict.fromkeys(fallback)) if args.provider == "gemini" else []
    args.model_chain = [args.model, *args.fallback_models]
    if args.output_prefix is None:
        args.output_prefix = (
            "experimental_patterns_report"
            if args.focus == "all"
            else f"experimental_patterns_report_{args.focus}"
        )
    if args.use_ai and not args.output_prefix.endswith("_ai"):
        args.output_prefix += "_ai"
    return args


def resolve_directories(
    input_dir: Path,
    explicit_download_index: Path | None,
) -> tuple[Path, Path | None, Path | None]:
    resolved = input_dir.expanduser().resolve()
    if not resolved.exists() or not resolved.is_dir():
        raise FileNotFoundError(f"Cartella di input non trovata: {resolved}")

    has_analysis_files = (
        (resolved / "analyses.json").is_file()
        or (resolved / "analysis_cache.jsonl").is_file()
    )
    if has_analysis_files:
        analysis_dir = resolved
        downloaded_dir: Path | None = None
        if resolved.name.endswith("_analysis"):
            candidate = resolved.with_name(resolved.name[: -len("_analysis")])
            if candidate.is_dir():
                downloaded_dir = candidate
        if downloaded_dir is None and (resolved.parent / "downloaded_files").is_dir():
            downloaded_dir = resolved.parent / "downloaded_files"
    else:
        downloaded_dir = resolved
        candidate_analysis = resolved.parent / f"{resolved.name}_analysis"
        if not candidate_analysis.is_dir():
            raise FileNotFoundError(
                f"Nessun analyses.json/analysis_cache.jsonl in {resolved} "
                f"e cartella analisi non trovata: {candidate_analysis}"
            )
        analysis_dir = candidate_analysis

    index_path: Path | None = None
    if explicit_download_index is not None:
        candidate = explicit_download_index.expanduser().resolve()
        if not candidate.is_file():
            raise FileNotFoundError(f"download_index.jsonl non trovato: {candidate}")
        index_path = candidate
    elif downloaded_dir is not None:
        for index_name in ("download_index.jsonl", ".download_index.jsonl"):
            candidate = downloaded_dir / index_name
            if candidate.is_file():
                index_path = candidate
                break

    return analysis_dir, downloaded_dir, index_path


# ---------------------------------------------------------------------------
# File I/O & Data Loading
# ---------------------------------------------------------------------------

def read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8-sig") as source:
        return json.load(source)


def read_jsonl(path: Path) -> tuple[list[dict[str, Any]], int]:
    records: list[dict[str, Any]] = []
    malformed = 0
    if not path.is_file():
        return records, malformed
    with path.open("r", encoding="utf-8-sig") as source:
        for line in source:
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                malformed += 1
                continue
            if isinstance(record, dict):
                records.append(record)
            else:
                malformed += 1
    return records, malformed


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            newline="\n",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary:
            temporary_path = Path(temporary.name)
            temporary.write(content)
            temporary.flush()
            os.fsync(temporary.fileno())
        os.replace(temporary_path, path)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def append_jsonl(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as output:
        output.write(json.dumps(record, ensure_ascii=False) + "\n")
        output.flush()
        os.fsync(output.fileno())


def load_download_inventory(index_path: Path | None) -> tuple[dict[str, str], dict[str, Any]]:
    if index_path is None or not index_path.is_file():
        return {}, {
            "index_found": False,
            "index_path": None,
            "unique_successful_files": 0,
            "unique_repositories": 0,
            "malformed_index_lines": 0,
        }

    entries, malformed = read_jsonl(index_path)
    latest_by_path: dict[str, dict[str, Any]] = {}
    for entry in entries:
        local_path = entry.get("local_path")
        status = entry.get("status")
        if local_path and status:
            latest_by_path[str(local_path)] = entry

    successful = [
        entry
        for entry in latest_by_path.values()
        if entry.get("status") in {"downloaded", "skipped_existing"}
    ]
    path_repositories: dict[str, str] = {}
    for entry in successful:
        repository = entry.get("repository")
        if not repository:
            continue
        local_path = Path(str(entry["local_path"]))
        if not local_path.is_absolute():
            local_path = index_path.parent / local_path
        path_repositories[str(local_path.resolve()).casefold()] = str(repository)
        path_repositories[Path(str(entry["local_path"])).name.casefold()] = str(repository)

    repo_count = len({str(entry["repository"]) for entry in successful if entry.get("repository")})
    return path_repositories, {
        "index_found": True,
        "index_path": str(index_path),
        "index_records": len(entries),
        "unique_successful_files": len(successful),
        "unique_repositories": repo_count,
        "malformed_index_lines": malformed,
    }


def load_analyses(analysis_dir: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    records_by_file: dict[tuple[str, str], dict[str, Any]] = {}
    analyses_path = analysis_dir / "analyses.json"
    if analyses_path.is_file():
        data = read_json(analyses_path)
        if not isinstance(data, list):
            raise ValueError(f"{analyses_path} deve contenere un array JSON")
        for record in data:
            if isinstance(record, dict) and record.get("relative_path"):
                key = (str(record["relative_path"]), str(record.get("sha256", "")))
                records_by_file[key] = record

    cache_entries, malformed_cache = read_jsonl(analysis_dir / "analysis_cache.jsonl")
    for entry in cache_entries:
        result = entry.get("result")
        if (
            entry.get("status") == "success"
            and isinstance(result, dict)
            and result.get("relative_path")
            and isinstance(result.get("observations"), list)
        ):
            key = (str(result["relative_path"]), str(result.get("sha256", "")))
            records_by_file[key] = result

    failures_list: list[dict[str, Any]] = []
    failures_json_path = analysis_dir / "failures.json"
    if failures_json_path.is_file():
        raw_failures = read_json(failures_json_path)
        if isinstance(raw_failures, list):
            failures_list = [item for item in raw_failures if isinstance(item, dict)]

    failures_jsonl, malformed_failures = read_jsonl(analysis_dir / "failures.jsonl")
    failed_files = {
        str(item.get("relative_path"))
        for item in [*failures_list, *failures_jsonl]
        if item.get("relative_path")
    }

    analyses = sorted(
        records_by_file.values(),
        key=lambda item: str(item.get("relative_path", "")).casefold(),
    )
    if not analyses:
        raise ValueError(f"Nessuna analisi valida trovata in {analysis_dir}")

    stats = {
        "successful_analysis_records": len(analyses),
        "failed_file_count": len(failed_files),
        "failure_log_entries": len(failures_jsonl),
        "malformed_cache_lines": malformed_cache,
        "malformed_failure_lines": malformed_failures,
    }
    return analyses, stats


def infer_repository(
    analysis: dict[str, Any],
    path_repositories: dict[str, str],
    downloaded_dir: Path | None,
) -> str | None:
    repository = analysis.get("repository")
    if repository:
        return str(repository)
    relative_path = str(analysis.get("relative_path") or "")
    if relative_path and downloaded_dir is not None:
        local_key = str((downloaded_dir / relative_path).resolve()).casefold()
        if local_key in path_repositories:
            return path_repositories[local_key]
    if relative_path:
        basename_key = Path(relative_path).name.casefold()
        if basename_key in path_repositories:
            return path_repositories[basename_key]
        parts = Path(relative_path).stem.split("__", 2)
        if len(parts) == 3 and parts[0] and parts[1]:
            return f"{parts[0]}/{parts[1]}"
    return None


# ---------------------------------------------------------------------------
# Semantic Normalization Helpers
# ---------------------------------------------------------------------------

def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)


def contains_template(value: Any) -> bool:
    if value is None:
        return False
    return bool(TEMPLATE_RE.search(str(value)))


def contains_doc_example(text: str) -> bool:
    lowered = text.casefold()
    return any(marker in lowered for marker in DOC_EXAMPLE_MARKERS)


def classify_topology_key(raw_key: Any) -> tuple[str, str]:
    if raw_key is None or str(raw_key).strip() == "":
        return "unspecified", "Non specificata"
    if isinstance(raw_key, list):
        sub_tiers = [classify_topology_key(item)[0] for item in raw_key]
        if "hostname" in sub_tiers and "zone" in sub_tiers:
            return "hostname_and_zone", "Hostname + Zona"
        return classify_topology_key(raw_key[0] if raw_key else None)

    key = str(raw_key).strip()
    if contains_template(key):
        return "templated", "Parametrizzata (template)"
    lowered = key.casefold()
    if lowered == "kubernetes.io/hostname" or "hostname" in lowered:
        return "hostname", "Nodo (kubernetes.io/hostname)"
    if (
        lowered in {"topology.kubernetes.io/zone", "failure-domain.beta.kubernetes.io/zone", "zone"}
        or lowered.endswith("/zone")
    ):
        return "zone", "Zona (topology.kubernetes.io/zone)"
    if (
        lowered in {"topology.kubernetes.io/region", "failure-domain.beta.kubernetes.io/region", "region"}
        or lowered.endswith("/region")
    ):
        return "region", "Regione (topology.kubernetes.io/region)"
    if lowered in {"kubernetes.io/os", "kubernetes.io/arch", "beta.kubernetes.io/os", "beta.kubernetes.io/arch"}:
        return "os_or_arch", f"OS/Arch ({key})"
    if any(token in lowered for token in ("nodepool", "node-pool", "capacity-type", "instance-type", "nodegroup")):
        return "nodepool_or_capacity", f"NodePool/Capacità ({key})"
    if lowered in {"string", "topology", "color"}:
        return "placeholder", f"Segnaposto ({key})"
    return "custom", f"Chiave custom ({key})"


def extract_first_value(mapping: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in mapping and mapping[key] is not None:
            return mapping[key]
    return None


def find_nested_field(obj: Any, target_key: str) -> Any:
    if isinstance(obj, dict):
        if target_key in obj and obj[target_key] is not None:
            return obj[target_key]
        for child in obj.values():
            found = find_nested_field(child, target_key)
            if found is not None:
                return found
    elif isinstance(obj, list):
        for item in obj:
            found = find_nested_field(item, target_key)
            if found is not None:
                return found
    return None


def normalize_max_skew(raw_skew: Any) -> tuple[str, str]:
    if raw_skew is None or str(raw_skew).strip() == "":
        return "unspecified", "non specificato"
    if isinstance(raw_skew, bool):
        return "unspecified", "non specificato"
    if isinstance(raw_skew, (int, float)):
        val = int(raw_skew)
        if val == 1:
            return "1", "1"
        if val > 1:
            return ">1", str(val)
        return str(val), str(val)
    text = str(raw_skew).strip()
    if contains_template(text):
        return "templated", text
    if text.isdigit():
        val = int(text)
        if val == 1:
            return "1", "1"
        if val > 1:
            return ">1", str(val)
        return str(val), str(val)
    return "other", text


def extract_node_affinity_expressions(params: dict[str, Any], config: dict[str, Any]) -> list[dict[str, Any]]:
    expressions: list[dict[str, Any]] = []

    def collect_from(node: Any) -> None:
        if isinstance(node, dict):
            if "key" in node or "operator" in node:
                expressions.append(
                    {
                        "key": node.get("key"),
                        "operator": node.get("operator"),
                        "values": node.get("values"),
                    }
                )
            for list_key in ("matchExpressions", "matchFields"):
                items = node.get(list_key)
                if isinstance(items, list):
                    for item in items:
                        if isinstance(item, dict):
                            expressions.append(
                                {
                                    "key": item.get("key"),
                                    "operator": item.get("operator"),
                                    "values": item.get("values"),
                                }
                            )
            for child_key, child_val in node.items():
                if child_key not in {"matchExpressions", "matchFields"} and isinstance(child_val, (dict, list)):
                    collect_from(child_val)
        elif isinstance(node, list):
            for item in node:
                collect_from(item)

    collect_from(params)
    if not expressions:
        collect_from(config)
    return [expr for expr in expressions if expr.get("key") or expr.get("operator")]


def classify_node_label_domain(expressions: list[dict[str, Any]]) -> tuple[str, str]:
    if not expressions:
        return "unspecified", "Selettore nodi generico/non specificato"
    keys = [str(expr.get("key") or "").strip() for expr in expressions if expr.get("key")]
    joined = " ".join(keys).casefold()
    if any(contains_template(key) for key in keys):
        return "templated", "Label nodo parametrizzata (template)"
    if any(tok in joined for tok in ("zone", "region", "failure-domain")):
        return "zone_or_region", "Zona/Regione"
    if any(tok in joined for tok in ("kubernetes.io/arch", "kubernetes.io/os")):
        return "arch_or_os", "Architettura/OS"
    if any(tok in joined for tok in ("node-role.kubernetes.io", "control-plane", "master", "worker")):
        return "node_role", "Ruolo nodo (control-plane/worker)"
    if any(tok in joined for tok in ("nodepool", "node-pool", "instance-type", "nodegroup", "karpenter", "capacity-type", "compute-type", "spot")):
        return "nodepool_or_instance", "NodePool/Tipo istanza/Spot"
    if any(tok in joined for tok in ("gpu", "nvidia", "accel", "disktype", "storage", "ssd", "ethernet", "coreweave")):
        return "hardware_or_gpu", "Hardware/GPU/Storage"
    return "custom_label", "Label nodo custom"


def classify_priority_tier(name: Any) -> tuple[str, str]:
    if name is None or str(name).strip() == "":
        return "unspecified", "Non specificata / vuota"
    text = str(name).strip()
    if contains_template(text):
        return "templated", "Parametrizzata (template Helm)"
    lowered = text.casefold()
    if lowered == "system-cluster-critical":
        return "system-cluster-critical", "system-cluster-critical (built-in cluster)"
    if lowered == "system-node-critical":
        return "system-node-critical", "system-node-critical (built-in nodo)"
    if "nonpreempt" in lowered or "non-preempt" in lowered:
        return "custom-nonpreempting", "Classe custom non-preempting"
    if any(tok in lowered for tok in ("high", "critical", "important", "infra", "platform", "prod", "urgent")):
        return "custom-high", "Classe custom alta priorità"
    if any(tok in lowered for tok in ("low", "medium", "default", "test", "placeholder", "batch")):
        return "custom-standard-or-low", "Classe custom standard/bassa/test"
    return "custom-named", "Classe custom applicativa"


def detect_artifact_flags(
    relative_path: str,
    observation: dict[str, Any],
    scope: dict[str, Any],
) -> dict[str, bool]:
    path_lower = relative_path.casefold()
    evidence = str(observation.get("evidence") or "")
    caveats = " ".join(str(item) for item in (observation.get("caveats") or []))
    blob = canonical_json(
        {
            "params": observation.get("parameters"),
            "config": observation.get("configuration"),
            "evidence": evidence,
            "caveats": caveats,
        }
    )
    kind = str(scope.get("kind") or "").casefold()
    is_crd = (
        "openapiv3schema" in blob.casefold()
        or "customresourcedefinition" in kind
        or "resourcedescriptor" in kind
        or "crd" in str(observation.get("pattern_name") or "").casefold()
    )
    is_helm = (
        any(tok in path_lower for tok in HELM_PATH_MARKERS)
        or "helm" in kind
        or "helm" in caveats.casefold()
    )
    is_test_or_example = any(tok in path_lower for tok in TEST_PATH_MARKERS) or contains_doc_example(blob)
    is_templated = contains_template(canonical_json(observation.get("parameters"))) or (
        "template" in caveats.casefold() and "{{" in blob
    )
    return {
        "is_templated": is_templated,
        "is_doc_or_test_fixture": is_test_or_example,
        "is_crd_schema": is_crd,
        "is_helm_chart_or_values": is_helm,
    }


def normalize_observation(
    observation: dict[str, Any],
    relative_path: str,
) -> dict[str, Any]:
    raw_family = str(observation.get("family") or "other")
    params = observation.get("parameters") if isinstance(observation.get("parameters"), dict) else {}
    config = observation.get("configuration") if isinstance(observation.get("configuration"), dict) else {}
    scope = observation.get("scope") if isinstance(observation.get("scope"), dict) else {}
    flags = detect_artifact_flags(relative_path, observation, scope)

    # Fix frequent LLM drift on topology spread hard/soft
    effective_family = raw_family
    when_raw = extract_first_value(params, "whenUnsatisfiable") or find_nested_field(config, "whenUnsatisfiable")
    if raw_family in {"topology_spread_hard", "topology_spread_soft", "topology_spread_other"} and isinstance(when_raw, str):
        if when_raw == "DoNotSchedule":
            effective_family = "topology_spread_hard"
        elif when_raw == "ScheduleAnyway":
            effective_family = "topology_spread_soft"

    family_corrected = effective_family != raw_family
    kind = str(scope.get("kind") or "").strip() or "Unspecified"

    # Default output structure
    canonical_id = ""
    category = ""
    title = ""
    abstract_params: dict[str, Any] = {}
    modifiers: list[str] = []
    observed_details: dict[str, Any] = {}
    is_generalizable = True

    # 1. Topology Spread
    if effective_family in {"topology_spread_hard", "topology_spread_soft", "topology_spread_other"}:
        category = "TopologySpreadConstraints"
        policy = "Hard" if effective_family == "topology_spread_hard" else ("Soft" if effective_family == "topology_spread_soft" else "Other")
        raw_key = extract_first_value(params, "topologyKey") or find_nested_field(config, "topologyKey")
        key_tier, key_label = classify_topology_key(raw_key)
        raw_skew = extract_first_value(params, "maxSkew")
        if raw_skew is None:
            raw_skew = find_nested_field(config, "maxSkew")
        skew_bucket, skew_val = normalize_max_skew(raw_skew)

        if flags["is_crd_schema"] or effective_family == "topology_spread_other" or (
            key_tier in {"unspecified", "placeholder"} and skew_bucket == "unspecified"
        ):
            canonical_id = "TSC:Other:IncompleteOrCRD"
            title = "TopologySpread incompleto, templated o schema CRD"
            is_generalizable = False
        elif key_tier == "templated" or skew_bucket == "templated":
            canonical_id = f"TSC:{policy}:Templated"
            title = f"TopologySpread {policy} con parametri templated"
            abstract_params = {"whenUnsatisfiable": when_raw or policy, "topologyKey": "<templated>", "maxSkew": skew_val}
        else:
            key_group = {
                "hostname": "Hostname",
                "zone": "Zone",
                "region": "Region",
                "os_or_arch": "OSOrArch",
                "nodepool_or_capacity": "NodePoolOrCapacity",
                "custom": "CustomKey",
            }.get(key_tier, "OtherKey")
            skew_tag = f"maxSkew={skew_bucket}" if skew_bucket in {"1", ">1"} else "maxSkew=Other"
            canonical_id = f"TSC:{policy}:{key_group}:{skew_tag}"
            when_label = "DoNotSchedule" if policy == "Hard" else "ScheduleAnyway"
            title = f"TopologySpread {when_label} su {key_label} ({skew_tag})"
            abstract_params = {
                "whenUnsatisfiable": when_label,
                "topologyKey_tier": key_group,
                "maxSkew_bucket": skew_bucket,
            }

        # Advanced scheduler modifiers
        min_domains = extract_first_value(params, "minDomains") or find_nested_field(config, "minDomains")
        node_taints = extract_first_value(params, "nodeTaintsPolicy") or find_nested_field(config, "nodeTaintsPolicy")
        node_aff = extract_first_value(params, "nodeAffinityPolicy") or find_nested_field(config, "nodeAffinityPolicy")
        match_label_keys = extract_first_value(params, "matchLabelKeys") or find_nested_field(config, "matchLabelKeys")
        if min_domains is not None:
            modifiers.append(f"minDomains={min_domains}")
        if node_taints is not None:
            modifiers.append(f"nodeTaintsPolicy={node_taints}")
        if node_aff is not None:
            modifiers.append(f"nodeAffinityPolicy={node_aff}")
        if match_label_keys is not None:
            modifiers.append("matchLabelKeys")

        has_selector = bool(
            extract_first_value(params, "labelSelector", "matchLabels", "matchExpressions")
            or find_nested_field(config, "labelSelector")
        )
        modifiers.append("with_labelSelector" if has_selector else "no_visible_selector")
        observed_details = {
            "raw_topologyKey": str(raw_key) if raw_key is not None else None,
            "raw_maxSkew": skew_val,
            "minDomains": str(min_domains) if min_domains is not None else None,
            "nodeTaintsPolicy": str(node_taints) if node_taints is not None else None,
            "nodeAffinityPolicy": str(node_aff) if node_aff is not None else None,
        }

    # 2. Pod Anti-Affinity
    elif effective_family in {"pod_anti_affinity_required", "pod_anti_affinity_preferred"}:
        category = "PodAntiAffinity"
        strength = "Required" if effective_family == "pod_anti_affinity_required" else "Preferred"
        raw_key = extract_first_value(params, "topologyKey", "antiAffinityTopologyKey") or find_nested_field(config, "topologyKey")
        key_tier, key_label = classify_topology_key(raw_key)
        weight = extract_first_value(params, "weight", "weights") or find_nested_field(config, "weight")

        if flags["is_crd_schema"]:
            canonical_id = "PodAntiAff:Other:CRDSchema"
            title = "PodAntiAffinity in schema CRD"
            is_generalizable = False
        elif key_tier in {"hostname", "zone", "region"}:
            group = key_tier.capitalize()
            canonical_id = f"PodAntiAff:{strength}:{group}"
            title = f"PodAntiAffinity {strength} su {key_label}"
        elif key_tier == "hostname_and_zone":
            canonical_id = f"PodAntiAff:{strength}:HostnameAndZone"
            title = f"PodAntiAffinity {strength} multi-livello (Hostname + Zona)"
        elif key_tier == "templated":
            canonical_id = f"PodAntiAff:{strength}:Templated"
            title = f"PodAntiAffinity {strength} templated"
        elif key_tier == "unspecified" and params.get("anti_affinity") is not None:
            canonical_id = f"PodAntiAff:{strength}:HelmToggle"
            title = f"PodAntiAffinity {strength} via flag Helm"
        else:
            canonical_id = f"PodAntiAff:{strength}:OtherOrUnspecified"
            title = f"PodAntiAffinity {strength} (topologyKey custom o non visibile)"

        abstract_params = {"strength": strength, "topologyKey_tier": key_tier}
        if weight is not None:
            modifiers.append(f"weight={weight}")
        observed_details = {
            "raw_topologyKey": str(raw_key) if raw_key is not None else None,
            "weight": str(weight) if weight is not None else None,
        }

    # 3. Pod Affinity
    elif effective_family in {"pod_affinity_required", "pod_affinity_preferred"}:
        category = "PodAffinity"
        strength = "Required" if effective_family == "pod_affinity_required" else "Preferred"
        raw_key = extract_first_value(params, "topologyKey") or find_nested_field(config, "topologyKey")
        key_tier, key_label = classify_topology_key(raw_key)
        weight = extract_first_value(params, "weight") or find_nested_field(config, "weight")

        if key_tier in {"hostname", "zone", "region"}:
            canonical_id = f"PodAff:{strength}:{key_tier.capitalize()}"
            title = f"PodAffinity {strength} su {key_label}"
        else:
            canonical_id = f"PodAff:{strength}:OtherOrUnspecified"
            title = f"PodAffinity {strength} (topologyKey custom o non visibile)"
        abstract_params = {"strength": strength, "topologyKey_tier": key_tier}
        if weight is not None:
            modifiers.append(f"weight={weight}")
        observed_details = {
            "raw_topologyKey": str(raw_key) if raw_key is not None else None,
            "weight": str(weight) if weight is not None else None,
        }

    # 4. Node Affinity
    elif effective_family in {"node_affinity_required", "node_affinity_preferred"}:
        category = "NodeAffinity"
        strength = "Required" if effective_family == "node_affinity_required" else "Preferred"
        expressions = extract_node_affinity_expressions(params, config)
        domain_id, domain_label = classify_node_label_domain(expressions)
        operators = sorted({str(expr.get("operator")) for expr in expressions if expr.get("operator")})
        weight = extract_first_value(params, "weight") or find_nested_field(config, "weight")

        if flags["is_crd_schema"]:
            canonical_id = "NodeAff:Other:CRDSchema"
            title = "NodeAffinity in schema CRD"
            is_generalizable = False
        else:
            domain_map = {
                "zone_or_region": "ZoneOrRegion",
                "arch_or_os": "ArchOrOS",
                "node_role": "ControlPlaneOrRole",
                "nodepool_or_instance": "NodePoolOrInstance",
                "hardware_or_gpu": "HardwareOrStorage",
                "templated": "Templated",
                "custom_label": "CustomLabel",
                "unspecified": "Unspecified",
            }
            canonical_id = f"NodeAff:{strength}:{domain_map.get(domain_id, 'CustomLabel')}"
            title = f"NodeAffinity {strength} su {domain_label}"

        abstract_params = {
            "strength": strength,
            "target_domain": domain_id,
            "operators": operators,
        }
        for op in operators:
            modifiers.append(f"operator={op}")
        if weight is not None:
            modifiers.append(f"weight={weight}")
        observed_details = {
            "keys": sorted({str(expr.get("key")) for expr in expressions if expr.get("key")}),
            "operators": operators,
            "weight": str(weight) if weight is not None else None,
        }

    # 5. PriorityClass Assignment & Definitions
    elif effective_family == "priority_class_assignment":
        category = "PriorityClass"
        prio_name = extract_first_value(params, "priorityClassName") or find_nested_field(config, "priorityClassName")
        tier_id, tier_label = classify_priority_tier(prio_name)
        canonical_id = f"Priority:Assign:{tier_id}"
        title = f"Assegnazione PriorityClass ({tier_label})"
        abstract_params = {"priority_tier": tier_id}
        observed_details = {"priorityClassName": str(prio_name) if prio_name is not None else None}

    elif effective_family in {"priority_class_definition", "priority_global_default", "priority_non_preempting"}:
        category = "PriorityClass"
        preemption = extract_first_value(params, "preemptionPolicy") or find_nested_field(config, "preemptionPolicy")
        global_def = extract_first_value(params, "globalDefault") or find_nested_field(config, "globalDefault")
        if effective_family == "priority_global_default" or global_def is True:
            canonical_id = "Priority:Def:GlobalDefault"
            title = "Definizione PriorityClass globalDefault=true"
        elif effective_family == "priority_non_preempting" or preemption == "Never":
            canonical_id = "Priority:Def:NonPreempting"
            title = "Definizione PriorityClass senza preemption (Never)"
        else:
            canonical_id = "Priority:Def:PreemptLowerPriority"
            title = "Definizione PriorityClass standard (PreemptLowerPriority)"
        val = extract_first_value(params, "value") or find_nested_field(config, "value")
        abstract_params = {"globalDefault": global_def, "preemptionPolicy": preemption or "PreemptLowerPriority"}
        observed_details = {"value": str(val) if val is not None else None}

    # 6. Combined / Other
    elif effective_family == "combined_scheduling":
        category = "CombinedDeclaration"
        canonical_id = "Combined:MultiConstraintWrapper"
        title = "Dichiarazione combinata multi-vincolo"
        is_generalizable = False
        observed_details = {"parameters": params}

    else:
        category = "Other"
        canonical_id = "Other:CRDSchemaOrHelmTemplate" if (flags["is_crd_schema"] or flags["is_templated"]) else "Other:Unclassified"
        title = "Schema CRD o snippet template generico"
        is_generalizable = False

    return {
        "canonical_id": canonical_id,
        "category": category,
        "title": title,
        "effective_family": effective_family,
        "raw_family": raw_family,
        "family_corrected": family_corrected,
        "is_generalizable": is_generalizable,
        "workload_kind": kind,
        "abstract_params": abstract_params,
        "modifiers": modifiers,
        "observed_details": observed_details,
        "flags": flags,
        "raw_pattern_name": str(observation.get("pattern_name") or ""),
        "evidence": str(observation.get("evidence") or ""),
        "confidence": str(observation.get("confidence") or "unknown"),
    }


def extract_combined_sub_ids(observation: dict[str, Any]) -> list[str]:
    """Recover explicit atomic constraints if an observation used family=combined_scheduling."""
    params = observation.get("parameters") if isinstance(observation.get("parameters"), dict) else {}
    config = observation.get("configuration") if isinstance(observation.get("configuration"), dict) else {}
    blob = canonical_json({"p": params, "c": config}).casefold()
    recovered: list[str] = []
    if "donotschedule" in blob and "topologyspread" in blob:
        if "hostname" in blob:
            recovered.append("TSC:Hard:Hostname:maxSkew=1")
        elif "zone" in blob:
            recovered.append("TSC:Hard:Zone:maxSkew=1")
    if "podantiaffinity" in blob:
        if "required" in blob:
            recovered.append("PodAntiAff:Required:Hostname")
        elif "preferred" in blob:
            recovered.append("PodAntiAff:Preferred:Hostname")
    if "nodeaffinity" in blob and "required" in blob:
        recovered.append("NodeAff:Required:CustomLabel")
    if "priorityclassname" in blob:
        recovered.append("Priority:Assign:custom-named")
    return recovered


def canonical_id_matches_focus(canonical_id: str, focus: str) -> bool:
    if focus == "all":
        return True
    if focus == "topology":
        return canonical_id.startswith("TSC:")
    if focus == "affinity":
        return canonical_id.startswith(("NodeAff:", "PodAff:", "PodAntiAff:"))
    if focus == "priority":
        return canonical_id.startswith("Priority:")
    return False


def observation_focus_topics(norm: dict[str, Any], observation: dict[str, Any]) -> set[str]:
    """Classify an observation into one or more focus topics: affinity, topology, priority."""
    category = norm["category"]
    if category == "TopologySpreadConstraints":
        return {"topology"}
    if category in {"NodeAffinity", "PodAffinity", "PodAntiAffinity"}:
        return {"affinity"}
    if category == "PriorityClass":
        return {"priority"}

    topics: set[str] = set()
    if norm["effective_family"] == "combined_scheduling":
        for sub_id in extract_combined_sub_ids(observation):
            for candidate in ("topology", "affinity", "priority"):
                if canonical_id_matches_focus(sub_id, candidate):
                    topics.add(candidate)

    text_blob = " ".join(
        [
            str(observation.get("feature") or ""),
            norm["raw_pattern_name"],
            norm["evidence"],
            canonical_json(observation.get("parameters") or {}),
        ]
    ).casefold()
    if "topologyspread" in text_blob or "topology_spread" in text_blob or "maxskew" in text_blob:
        topics.add("topology")
    if (
        "affinity" in text_blob
        or "nodeaffinity" in text_blob
        or "podaffinity" in text_blob
        or "podantiaffinity" in text_blob
    ):
        topics.add("affinity")
    if "priorityclass" in text_blob or "priority_class" in text_blob:
        topics.add("priority")
    return topics


# ---------------------------------------------------------------------------
# Deterministic Scenario Blueprints (for --no-ai and grounded metadata)
# ---------------------------------------------------------------------------

def build_experimental_blueprint(pattern_id: str, pattern_data: dict[str, Any]) -> dict[str, Any]:
    """Generate a precise, reproducible experimental scenario spec for a canonical pattern."""
    if pattern_id.startswith("TSC:Hard:Hostname:maxSkew=1"):
        return {
            "objective": "Verificare il bilanciamento stretto per nodo e il blocco in Pending quando i pod superano la capacità di skew tra nodi.",
            "cluster_topology": "Cluster multi-nodo con N nodi worker omogenei etichettati con `kubernetes.io/hostname` (es. N=3 o N=4).",
            "workload_spec": {
                "kind": "Deployment",
                "replicas": "N + 2 (es. 5 repliche su 3 nodi, o test progressivo 1..N+2)",
                "topologySpreadConstraints": [
                    {
                        "maxSkew": 1,
                        "topologyKey": "kubernetes.io/hostname",
                        "whenUnsatisfiable": "DoNotSchedule",
                        "labelSelector": {"matchLabels": {"app": "<workload-name>"}},
                    }
                ],
            },
            "trigger_condition": "Portare le repliche a N+2 o drenare/cordonare 1 nodo lasciando skew > 1 rispetto a un nodo vuoto/indisponibile.",
            "expected_behavior": "Con tutti i nodi disponibili, i pod si distribuiscono uniformemente (differenza <= 1). Con nodi vincolati o capacita satura per skew, le repliche eccedenti restano Pending (FailedScheduling: didn't match pod topology spread constraints).",
            "metrics_to_collect": ["Conteggio pod Running vs Pending", "Distribuzione pod per nodo (skew max-min)", "Latenza di scheduling"],
        }

    if pattern_id.startswith("TSC:Hard:Hostname:maxSkew>1"):
        return {
            "objective": "Valutare la tolleranza di sbilanciamento controllato (maxSkew >= 2) prima del blocco dello scheduling.",
            "cluster_topology": "Cluster con N=3 nodi worker etichettati `kubernetes.io/hostname`.",
            "workload_spec": {
                "kind": "Deployment",
                "replicas": 6,
                "topologySpreadConstraints": [
                    {
                        "maxSkew": 2,
                        "topologyKey": "kubernetes.io/hostname",
                        "whenUnsatisfiable": "DoNotSchedule",
                        "labelSelector": {"matchLabels": {"app": "<workload-name>"}},
                    }
                ],
            },
            "trigger_condition": "Rendere non schedulabile 1 nodo su 3 e scalare progressivamente da 2 a 6 repliche.",
            "expected_behavior": "Lo scheduler consente fino a `min_node_count + maxSkew` pod sui nodi attivi prima di bloccare in Pending.",
            "metrics_to_collect": ["Soglia di repliche prima di Pending", "Skew effettivo osservato"],
        }

    if pattern_id.startswith("TSC:Hard:Zone:maxSkew=1"):
        return {
            "objective": "Testare l'alta affidabilità multi-zona con vincolo rigido di bilanciamento tra zone di disponibilità.",
            "cluster_topology": "Cluster suddiviso in Z=3 zone (`topology.kubernetes.io/zone`: zone-a, zone-b, zone-c), con 2 nodi per zona (6 nodi totali).",
            "workload_spec": {
                "kind": "Deployment",
                "replicas": 6,
                "topologySpreadConstraints": [
                    {
                        "maxSkew": 1,
                        "topologyKey": "topology.kubernetes.io/zone",
                        "whenUnsatisfiable": "DoNotSchedule",
                        "labelSelector": {"matchLabels": {"app": "<workload-name>"}},
                    }
                ],
            },
            "trigger_condition": "Simulare il guasto o taint di tutti i nodi di `zone-c` mantenendo attive le repliche nelle altre due zone.",
            "expected_behavior": "Se una zona resta a 0 pod e le altre raggiungono 1 pod ciascuna, i nuovi pod oltre skew=1 restano Pending (a meno di usare `minDomains` o nodeTaintsPolicy).",
            "metrics_to_collect": ["Pod per zona", "Numero di pod Pending dopo guasto di zona", "Impatto di minDomains / nodeTaintsPolicy"],
        }

    if pattern_id.startswith("TSC:Soft:"):
        key = "topology.kubernetes.io/zone" if ":Zone:" in pattern_id else "kubernetes.io/hostname"
        skew_val = 2 if "maxSkew=>1" in pattern_id else 1
        return {
            "objective": f"Misurare la capacità di best-effort balancing (`maxSkew={skew_val}`) quando il vincolo non blocca lo scheduling (`ScheduleAnyway`).",
            "cluster_topology": f"Cluster con 3 domini `{key}` di capacità asimmetrica (es. risorse libere diverse).",
            "workload_spec": {
                "kind": "Deployment",
                "replicas": 6 if skew_val == 1 else 8,
                "topologySpreadConstraints": [
                    {
                        "maxSkew": skew_val,
                        "topologyKey": key,
                        "whenUnsatisfiable": "ScheduleAnyway",
                        "labelSelector": {"matchLabels": {"app": "<workload-name>"}},
                    }
                ],
            },
            "trigger_condition": "Saturare CPU/RAM in uno dei domini e scalare il Deployment.",
            "expected_behavior": "Nessun pod resta Pending per skew: kube-scheduler penalizza via scoring il dominio sbilanciato ma posiziona comunque le repliche nei domini disponibili.",
            "metrics_to_collect": ["Skew risultante sotto pressione risorse", "Tempo di scheduling", "0 pod Pending per topology"],
        }

    if pattern_id == "PodAntiAff:Required:Hostname":
        return {
            "objective": "Imporre esclusività stretta (massimo 1 replica per nodo) tramite podAntiAffinity obbligatoria.",
            "cluster_topology": "Cluster con N=3 nodi etichettati `kubernetes.io/hostname`.",
            "workload_spec": {
                "kind": "StatefulSet | Deployment",
                "replicas": "N + 1 (es. 4 repliche su 3 nodi)",
                "affinity": {
                    "podAntiAffinity": {
                        "requiredDuringSchedulingIgnoredDuringExecution": [
                            {
                                "topologyKey": "kubernetes.io/hostname",
                                "labelSelector": {"matchLabels": {"app": "<workload-name>"}},
                            }
                        ]
                    }
                },
            },
            "trigger_condition": "Scalare le repliche a N+1 (superiore al numero di nodi disponibili).",
            "expected_behavior": "Esattamente N pod vanno in Running (1 per nodo); l'(N+1)-esimo resta Pending indipendentemente da CPU/RAM libere.",
            "metrics_to_collect": ["Numero massimo di pod Running (= N)", "Eventi FailedScheduling sull'eccedenza"],
        }

    if pattern_id == "PodAntiAff:Preferred:Hostname":
        return {
            "objective": "Valutare la dispersione preferenziale (best-effort) tra nodi con peso configurabile (tipicamente 100 o 1).",
            "cluster_topology": "Cluster con N=3 nodi; 1 nodo con maggiore disponibilità o affinity preferenziale concorrente.",
            "workload_spec": {
                "kind": "Deployment",
                "replicas": 5,
                "affinity": {
                    "podAntiAffinity": {
                        "preferredDuringSchedulingIgnoredDuringExecution": [
                            {
                                "weight": 100,
                                "podAffinityTerm": {
                                    "topologyKey": "kubernetes.io/hostname",
                                    "labelSelector": {"matchLabels": {"app": "<workload-name>"}},
                                },
                            }
                        ]
                    }
                },
            },
            "trigger_condition": "Scalare oltre N repliche o combinare con altri plugin di scoring.",
            "expected_behavior": "I primi N pod tendono a distribuirsi su nodi distinti; i successivi coesistono sullo stesso nodo senza restare Pending.",
            "metrics_to_collect": ["Varianza del numero di pod per nodo", "Confronto distribuzione con peso 1 vs 100"],
        }

    if pattern_id == "PodAff:Required:Hostname":
        return {
            "objective": "Verificare la co-localizzazione forzata sullo stesso nodo con un pod compagno (es. sidecar/agent/daemon).",
            "cluster_topology": "Cluster con N>=3 nodi; un pod target con label `<companion-label>` schedulato su un sottoinsieme dei nodi.",
            "workload_spec": {
                "kind": "Deployment",
                "replicas": 2,
                "affinity": {
                    "podAffinity": {
                        "requiredDuringSchedulingIgnoredDuringExecution": [
                            {
                                "topologyKey": "kubernetes.io/hostname",
                                "labelSelector": {"matchLabels": {"app": "<companion-workload>"}},
                            }
                        ]
                    }
                },
            },
            "trigger_condition": "Avviare prima o dopo il workload target, oppure eliminare i pod compagni da un nodo.",
            "expected_behavior": "I pod si schedulano esclusivamente sui nodi che ospitano almeno un pod `<companion-workload>` attivo; restano Pending se assente.",
            "metrics_to_collect": ["Tasso di co-localizzazione sullo stesso hostname", "Stato Pending in assenza del pod compagno"],
        }

    if pattern_id.startswith("NodeAff:Required:"):
        target_labels = {
            "NodeAff:Required:ZoneOrRegion": ("topology.kubernetes.io/zone", "In", ["zone-a", "zone-b"]),
            "NodeAff:Required:ArchOrOS": ("kubernetes.io/arch", "In", ["amd64", "arm64"]),
            "NodeAff:Required:ControlPlaneOrRole": ("node-role.kubernetes.io/control-plane", "Exists", None),
            "NodeAff:Required:NodePoolOrInstance": ("node.kubernetes.io/instance-type", "In", ["pool-compute"]),
            "NodeAff:Required:HardwareOrStorage": ("hardware.example/accelerator", "In", ["gpu"]),
        }.get(pattern_id, ("workload-pool", "In", ["dedicated"]))
        key, op, vals = target_labels
        expr: dict[str, Any] = {"key": key, "operator": op}
        if vals is not None:
            expr["values"] = vals
        return {
            "objective": f"Testare il filtraggio hard dei nodi tramite nodeAffinity ({key} {op}).",
            "cluster_topology": f"Cluster eterogeneo con parte dei nodi etichettata `{key}` e parte priva dell'etichetta (o con valore escluso).",
            "workload_spec": {
                "kind": "Deployment",
                "replicas": 3,
                "affinity": {
                    "nodeAffinity": {
                        "requiredDuringSchedulingIgnoredDuringExecution": {
                            "nodeSelectorTerms": [{"matchExpressions": [expr]}]
                        }
                    }
                },
            },
            "trigger_condition": "Saturare i nodi compatibili lasciando risorse libere solo sui nodi non corrispondenti.",
            "expected_behavior": "I pod vengono confinati ai soli nodi idonei; al loro esaurimento vanno Pending pur essendoci capacità libera altrove.",
            "metrics_to_collect": ["Percentuale di pod sui nodi target (attesa 100%)", "Pending rate a saturazione del pool"],
        }

    if pattern_id.startswith("NodeAff:Preferred:"):
        target_labels = {
            "NodeAff:Preferred:ZoneOrRegion": ("topology.kubernetes.io/zone", "In", ["zone-a"]),
            "NodeAff:Preferred:NodePoolOrInstance": ("node.kubernetes.io/instance-type", "In", ["pool-compute"]),
            "NodeAff:Preferred:ControlPlaneOrRole": ("node-role.kubernetes.io/worker", "Exists", None),
        }.get(pattern_id, ("workload-tier", "In", ["preferred"]))
        key, op, vals = target_labels
        expr_pref: dict[str, Any] = {"key": key, "operator": op}
        if vals is not None:
            expr_pref["values"] = vals
        return {
            "objective": f"Valutare lo scoring preferenziale dei nodi tramite nodeAffinity preferred ({key} {op}, weight configurabile).",
            "cluster_topology": f"Cluster eterogeneo con nodi etichettati `{key}` e nodi privi dell'etichetta.",
            "workload_spec": {
                "kind": "Deployment",
                "replicas": 4,
                "affinity": {
                    "nodeAffinity": {
                        "preferredDuringSchedulingIgnoredDuringExecution": [
                            {
                                "weight": 100,
                                "preference": {"matchExpressions": [expr_pref]},
                            }
                        ]
                    }
                },
            },
            "trigger_condition": "Saturare prima i nodi preferiti e verificare il fallback sui nodi rimanenti.",
            "expected_behavior": "I primi pod vengono allocati sui nodi preferiti; all'esaurimento di questi, le repliche successive vengono schedulate sui nodi restanti senza blocco.",
            "metrics_to_collect": ["Distribuzione pod tra nodi preferiti e secondari", "Impatto di weight=1 vs weight=100"],
        }

    if pattern_id == "Priority:Def:PreemptLowerPriority":
        return {
            "objective": "Verificare la definizione di PriorityClass con preemption abilitata (`PreemptLowerPriority`) e l'eviction di pod meno prioritari.",
            "cluster_topology": "Cluster saturo con due PriorityClass (`low-prio`: value=100, `high-prio`: value=10000, preemptionPolicy=PreemptLowerPriority).",
            "workload_spec": {
                "apiVersion": "scheduling.k8s.io/v1",
                "kind": "PriorityClass",
                "metadata": {"name": "high-priority"},
                "value": 10000,
                "preemptionPolicy": "PreemptLowerPriority",
                "globalDefault": False,
            },
            "trigger_condition": "Riempire il cluster con pod `low-prio`, poi sottomettere pod con `priorityClassName: high-priority`.",
            "expected_behavior": "Lo scheduler seleziona vittime `low-prio` sullo stesso nodo, le termina (Preempted) e schedula i pod ad alta priorità.",
            "metrics_to_collect": ["Numero di eviction/preemption", "Latenza di preemption", "Pod Running per classe"],
        }

    if pattern_id == "Priority:Def:NonPreempting":
        return {
            "objective": "Testare PriorityClass non-preempting (`preemptionPolicy: Never`): ordinamento prioritario in coda senza eviction di pod attivi.",
            "cluster_topology": "Cluster saturo con `low-prio` (100), `high-nonpreempt` (10000, preemptionPolicy=Never) e un workload `medium` in coda.",
            "workload_spec": {
                "apiVersion": "scheduling.k8s.io/v1",
                "kind": "PriorityClass",
                "metadata": {"name": "high-nonpreempting"},
                "value": 10000,
                "preemptionPolicy": "Never",
                "globalDefault": False,
            },
            "trigger_condition": "Sottomettere pod `high-nonpreempt` mentre il cluster è saturo, poi liberare gradualmente risorse.",
            "expected_behavior": "Nessun pod `low-prio` viene terminato; i pod `high-nonpreempt` restano Pending ma vengono schedulati prima dei pod `medium` appena si libera capacità.",
            "metrics_to_collect": ["0 preemption eseguite", "Ordine di scheduling al rilascio risorse"],
        }

    if pattern_id == "Priority:Def:GlobalDefault":
        return {
            "objective": "Verificare l'assegnazione automatica della PriorityClass marcata `globalDefault: true` ai pod senza `priorityClassName` esplicito.",
            "cluster_topology": "Cluster con una PriorityClass `globalDefault: true` (es. value=0 o negativo) e una classe alta esplicita.",
            "workload_spec": {
                "apiVersion": "scheduling.k8s.io/v1",
                "kind": "PriorityClass",
                "metadata": {"name": "default-priority"},
                "value": 100,
                "globalDefault": True,
                "preemptionPolicy": "PreemptLowerPriority",
            },
            "trigger_condition": "Creare un Deployment privo del campo `spec.priorityClassName`.",
            "expected_behavior": "Il Priority admission controller valorizza automaticamente `priorityClassName` e `priority` del pod con quelli della classe globale.",
            "metrics_to_collect": ["Valore `spec.priority` assegnato ai pod senza classe esplicita", "Comportamento rispetto a classi superiori/inferiori"],
        }

    if pattern_id.startswith("Priority:Assign:"):
        prio_name = {
            "Priority:Assign:system-cluster-critical": "system-cluster-critical",
            "Priority:Assign:system-node-critical": "system-node-critical",
            "Priority:Assign:custom-nonpreempting": "high-priority-nonpreempting",
        }.get(pattern_id, "high-priority")
        non_preempt = pattern_id == "Priority:Assign:custom-nonpreempting"
        return {
            "objective": "Valutare ordinamento in coda e preemption rispetto a workload di bassa priorità in cluster saturo.",
            "cluster_topology": "Cluster a capacità limitata saturato al ~95% da pod filler `low-priority` (valore 100).",
            "workload_spec": {
                "kind": "Deployment",
                "replicas": 3,
                "priorityClassName": prio_name,
                "priorityClass_definition": {
                    "value": 1000000 if "system-" not in prio_name else "built-in",
                    "preemptionPolicy": "Never" if non_preempt else "PreemptLowerPriority",
                },
            },
            "trigger_condition": "Sottomettere i pod ad alta priorità mentre la coda contiene già pod a bassa priorità o il cluster è pieno.",
            "expected_behavior": (
                "I pod sorpassano la coda di priorità ma attendono risorse libere senza evictare pod in esecuzione."
                if non_preempt
                else "Lo scheduler seleziona e termina (evict) i pod `low-priority` necessari per liberare spazio ai pod critici."
            ),
            "metrics_to_collect": ["Numero di preemption eseguite", "Tempo tra creazione pod e inizio esecuzione", "Ordine di dequeue"],
        }

    return {
        "objective": f"Riprodurre il pattern `{pattern_id}` con i parametri osservati.",
        "cluster_topology": "Cluster standard a 3 nodi su 2-3 zone.",
        "workload_spec": pattern_data.get("sample_configuration") or pattern_data.get("abstract_params") or {},
        "trigger_condition": "Variare repliche e disponibilità dei domini per verificare filtraggio e scoring.",
        "expected_behavior": "Comportamento coerente con i parametri dichiarati.",
        "metrics_to_collect": ["Pod Running/Pending", "Distribuzione per nodo/zona"],
    }


def build_composite_blueprint(combo_ids: list[str]) -> dict[str, Any]:
    has_tsc_host = any(cid.startswith("TSC:Hard:Hostname") for cid in combo_ids)
    has_tsc_zone = any(cid.startswith("TSC:Hard:Zone") for cid in combo_ids)
    has_soft_zone = any(cid.startswith("TSC:Soft:Zone") for cid in combo_ids)
    has_soft_host = any(cid.startswith("TSC:Soft:Hostname") for cid in combo_ids)
    has_anti_req = any(cid.startswith("PodAntiAff:Required") for cid in combo_ids)
    has_anti_pref = any(cid.startswith("PodAntiAff:Preferred") for cid in combo_ids)
    has_node_req = any(cid.startswith("NodeAff:Required") for cid in combo_ids)
    has_prio = any(cid.startswith("Priority:") for cid in combo_ids)

    parts = []
    topology_bits = []
    stress_bits = []

    if has_tsc_host and has_soft_zone:
        parts.append("Spread rigido su hostname + spread preferenziale su zona (tolleranza ai guasti di nodo, bilanciamento elastico tra AZ)")
    elif has_tsc_zone and has_soft_host:
        parts.append("Spread rigido su zona + spread preferenziale su hostname (garanzia multi-AZ senza bloccare su singolo nodo)")
    elif has_tsc_host and has_tsc_zone:
        parts.append("Doppio spread rigido su zona e su hostname (vincolo stretto su entrambi i livelli topologici)")
    elif has_tsc_zone and has_soft_zone:
        parts.append("Coesistenza di regole hard e soft su zona nello stesso manifest/chart (es. componenti critiche vs accessorie)")

    if has_anti_req and has_tsc_zone:
        parts.append("Modello HA a due livelli: esclusione stretta per nodo (podAntiAffinity required) + bilanciamento rigido tra zone (topologySpreadConstraints)")
    elif has_anti_req and has_tsc_host:
        parts.append("Ridondanza difensiva: podAntiAffinity required + topologySpreadConstraints hard su hostname")
    elif has_anti_pref and (has_tsc_host or has_tsc_zone):
        parts.append("Spread hard combinato con podAntiAffinity preferenziale per ulteriore dispersione in fase di Score")
    elif has_anti_pref:
        parts.append("Scoring preferenziale con podAntiAffinity")

    if has_node_req:
        parts.append("Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria")
        topology_bits.append("pool di nodi etichettati + nodi esclusi dal selettore")
    if has_prio:
        parts.append("Prioritizzazione/preemption tramite priorityClassName")
        topology_bits.append("PriorityClass definite + workload filler a bassa priorità")
        stress_bits.append("saturazione risorse con pod a bassa priorità per testare preemption")

    if has_tsc_zone or has_soft_zone:
        topology_bits.insert(0, "3 zone (`topology.kubernetes.io/zone`) x 2 nodi per zona (6 nodi totali)")
        stress_bits.insert(0, "guasto/cordon di una zona o scalabilità repliche > numero nodi idonei")
    else:
        topology_bits.insert(0, "3-4 nodi worker etichettati con `kubernetes.io/hostname`")
        stress_bits.insert(0, "scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo")

    return {
        "interaction_summary": "; ".join(parts) if parts else "Combinazione multi-vincolo nello stesso template/manifest.",
        "cluster_topology": "Cluster con " + ", ".join(topology_bits) + ".",
        "stress_condition": "; ".join(stress_bits) + ".",
        "expected_interaction": "Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.",
    }


# ---------------------------------------------------------------------------
# Aggregation Engine (Deterministic)
# ---------------------------------------------------------------------------

def aggregate_dataset(
    analyses: list[dict[str, Any]],
    path_repositories: dict[str, str],
    downloaded_dir: Path | None,
    inventory: dict[str, Any],
    min_repositories: int,
    focus: str = "all",
) -> dict[str, Any]:
    analyzed_repositories: set[str] = set()
    analyzed_files: set[str] = set()
    files_with_observations: set[str] = set()
    files_matching_focus: set[str] = set()
    repos_matching_focus: set[str] = set()
    files_with_generalizable: set[str] = set()
    repos_with_generalizable: set[str] = set()

    atomic_buckets: dict[str, dict[str, Any]] = {}
    composite_buckets: dict[tuple[str, ...], dict[str, Any]] = {}
    macro_combo_buckets: dict[tuple[str, ...], dict[str, Any]] = {}
    family_corrections = 0
    total_observations_all = 0
    total_observations_focused = 0

    artifact_repo_sets: dict[str, set[str]] = defaultdict(set)
    artifact_file_counts: Counter[str] = Counter()

    for analysis in analyses:
        relative_path = str(analysis.get("relative_path") or "")
        repository = infer_repository(analysis, path_repositories, downloaded_dir)
        if relative_path:
            analyzed_files.add(relative_path)
        if repository:
            analyzed_repositories.add(repository)

        observations = analysis.get("observations")
        if not isinstance(observations, list) or not observations:
            continue
        if relative_path:
            files_with_observations.add(relative_path)

        file_generalizable_ids: set[str] = set()
        file_focused_generalizable_ids: set[str] = set()
        file_kinds: set[str] = set()
        file_focused_kinds: set[str] = set()
        file_concrete_focused = False
        file_has_focus_obs = False

        for observation in observations:
            if not isinstance(observation, dict):
                continue
            total_observations_all += 1
            norm = normalize_observation(observation, relative_path)
            if norm["family_corrected"]:
                family_corrections += 1

            cid = norm["canonical_id"]
            if norm["workload_kind"] != "Unspecified":
                file_kinds.add(norm["workload_kind"])

            # Always track file-level generalizable IDs so composite profiles capture
            # how focused constraints co-occur with other scheduling mechanisms.
            if norm["is_generalizable"]:
                file_generalizable_ids.add(cid)
            elif norm["effective_family"] == "combined_scheduling":
                for recovered_id in extract_combined_sub_ids(observation):
                    file_generalizable_ids.add(recovered_id)

            topics = observation_focus_topics(norm, observation)
            matches_focus = focus == "all" or focus in topics
            if not matches_focus:
                continue

            file_has_focus_obs = True
            total_observations_focused += 1
            if norm["workload_kind"] != "Unspecified":
                file_focused_kinds.add(norm["workload_kind"])

            if cid not in atomic_buckets:
                atomic_buckets[cid] = {
                    "canonical_id": cid,
                    "category": norm["category"],
                    "title": norm["title"],
                    "is_generalizable": norm["is_generalizable"],
                    "abstract_params": norm["abstract_params"],
                    "repositories": set(),
                    "concrete_repositories": set(),
                    "templated_or_fixture_repositories": set(),
                    "files": set(),
                    "observation_count": 0,
                    "workload_kinds": Counter(),
                    "modifiers": defaultdict(set),
                    "observed_topology_keys": defaultdict(set),
                    "observed_max_skews": defaultdict(set),
                    "observed_min_domains": defaultdict(set),
                    "observed_weights": defaultdict(set),
                    "observed_node_keys": defaultdict(set),
                    "observed_priority_names": defaultdict(set),
                    "confidence_counts": Counter(),
                    "sample_configuration": observation.get("configuration") if isinstance(observation.get("configuration"), dict) else {},
                    "examples": [],
                }

            bucket = atomic_buckets[cid]
            bucket["observation_count"] += 1
            bucket["confidence_counts"][norm["confidence"]] += 1
            if norm["workload_kind"] != "Unspecified":
                bucket["workload_kinds"][norm["workload_kind"]] += 1
            if relative_path:
                bucket["files"].add(relative_path)

            flags = norm["flags"]
            is_concrete = not (flags["is_templated"] or flags["is_doc_or_test_fixture"] or flags["is_crd_schema"])
            if flags["is_helm_chart_or_values"]:
                artifact_file_counts["helm_values_or_chart"] += 1
                if repository:
                    artifact_repo_sets["helm_values_or_chart"].add(repository)
            if flags["is_doc_or_test_fixture"]:
                artifact_file_counts["doc_or_test_fixture"] += 1
                if repository:
                    artifact_repo_sets["doc_or_test_fixture"].add(repository)
            if flags["is_templated"]:
                artifact_file_counts["templated_values"] += 1
                if repository:
                    artifact_repo_sets["templated_values"].add(repository)
            if flags["is_crd_schema"]:
                artifact_file_counts["crd_schema"] += 1
                if repository:
                    artifact_repo_sets["crd_schema"].add(repository)
            if is_concrete:
                artifact_file_counts["concrete_static_config"] += 1
                if repository:
                    artifact_repo_sets["concrete_static_config"].add(repository)

            if repository:
                bucket["repositories"].add(repository)
                if is_concrete:
                    bucket["concrete_repositories"].add(repository)
                else:
                    bucket["templated_or_fixture_repositories"].add(repository)

                for mod in norm["modifiers"]:
                    bucket["modifiers"][mod].add(repository)
                details = norm["observed_details"]
                if details.get("raw_topologyKey"):
                    bucket["observed_topology_keys"][details["raw_topologyKey"]].add(repository)
                if details.get("raw_maxSkew"):
                    bucket["observed_max_skews"][details["raw_maxSkew"]].add(repository)
                if details.get("minDomains"):
                    bucket["observed_min_domains"][details["minDomains"]].add(repository)
                if details.get("weight"):
                    bucket["observed_weights"][details["weight"]].add(repository)
                for nkey in details.get("keys") or []:
                    bucket["observed_node_keys"][nkey].add(repository)
                if details.get("priorityClassName"):
                    bucket["observed_priority_names"][details["priorityClassName"]].add(repository)

            if len(bucket["examples"]) < 3:
                bucket["examples"].append(
                    {
                        "repository": repository,
                        "file": relative_path,
                        "workload_kind": norm["workload_kind"],
                        "evidence": norm["evidence"],
                    }
                )

            if norm["is_generalizable"]:
                file_focused_generalizable_ids.add(cid)
                if is_concrete:
                    file_concrete_focused = True
            elif norm["effective_family"] == "combined_scheduling":
                for recovered_id in extract_combined_sub_ids(observation):
                    if focus == "all" or canonical_id_matches_focus(recovered_id, focus):
                        file_focused_generalizable_ids.add(recovered_id)

        if file_has_focus_obs:
            if relative_path:
                files_matching_focus.add(relative_path)
            if repository:
                repos_matching_focus.add(repository)

        if file_focused_generalizable_ids:
            if relative_path:
                files_with_generalizable.add(relative_path)
            if repository:
                repos_with_generalizable.add(repository)

        if len(file_generalizable_ids) >= 2 and (
            focus == "all" or any(canonical_id_matches_focus(pid, focus) for pid in file_generalizable_ids)
        ):
            combo_key = tuple(sorted(file_generalizable_ids))
            if combo_key not in composite_buckets:
                composite_buckets[combo_key] = {
                    "pattern_ids": list(combo_key),
                    "repositories": set(),
                    "concrete_repositories": set(),
                    "files": set(),
                    "workload_kinds": Counter(),
                    "examples": [],
                }
            cb = composite_buckets[combo_key]
            if repository:
                cb["repositories"].add(repository)
                if file_concrete_focused:
                    cb["concrete_repositories"].add(repository)
            if relative_path:
                cb["files"].add(relative_path)
            for k in (file_focused_kinds or file_kinds):
                cb["workload_kinds"][k] += 1
            if len(cb["examples"]) < 3:
                cb["examples"].append({"repository": repository, "file": relative_path})

            # Macro-category grouping (collapses maxSkew/label variants to see high-level combos)
            macro_key = tuple(sorted({":".join(pid.split(":")[:3]) for pid in file_generalizable_ids}))
            if len(macro_key) >= 2:
                if macro_key not in macro_combo_buckets:
                    macro_combo_buckets[macro_key] = {
                        "macro_ids": list(macro_key),
                        "repositories": set(),
                        "files": set(),
                    }
                if repository:
                    macro_combo_buckets[macro_key]["repositories"].add(repository)
                if relative_path:
                    macro_combo_buckets[macro_key]["files"].add(relative_path)

    total_analyzed = len(analyzed_repositories)
    total_indexed = int(inventory.get("unique_repositories") or 0)
    total_focus_repos = len(repos_matching_focus)

    def pct(count: int, denom: int) -> float | None:
        return round(100.0 * count / denom, 2) if denom else None

    def top_repo_values(mapping: dict[str, set[str]], limit: int = 8) -> list[dict[str, Any]]:
        ordered = sorted(mapping.items(), key=lambda item: (-len(item[1]), item[0]))
        return [{"value": k, "repository_count": len(repos)} for k, repos in ordered[:limit]]

    atomic_patterns: list[dict[str, Any]] = []
    atomic_repo_lookup: dict[str, set[str]] = {}
    atomic_file_lookup: dict[str, set[str]] = {}

    for cid, bucket in atomic_buckets.items():
        repos = bucket["repositories"]
        files = bucket["files"]
        atomic_repo_lookup[cid] = set(repos)
        atomic_file_lookup[cid] = set(files)
        entry = {
            "canonical_id": cid,
            "category": bucket["category"],
            "title": bucket["title"],
            "is_generalizable": bucket["is_generalizable"],
            "repository_count": len(repos),
            "concrete_repository_count": len(bucket["concrete_repositories"]),
            "templated_or_fixture_repository_count": len(bucket["templated_or_fixture_repositories"]),
            "percentage_of_analyzed_repositories": pct(len(repos), total_analyzed) or 0.0,
            "percentage_of_focus_repositories": pct(len(repos), total_focus_repos) if focus != "all" else None,
            "percentage_of_indexed_repositories": pct(len(repos), total_indexed),
            "file_count": len(files),
            "observation_count": bucket["observation_count"],
            "abstract_params": bucket["abstract_params"],
            "modifiers": top_repo_values(bucket["modifiers"], limit=10),
            "observed_topology_keys": top_repo_values(bucket["observed_topology_keys"], limit=8),
            "observed_max_skews": top_repo_values(bucket["observed_max_skews"], limit=6),
            "observed_min_domains": top_repo_values(bucket["observed_min_domains"], limit=6),
            "observed_weights": top_repo_values(bucket["observed_weights"], limit=6),
            "observed_node_keys": top_repo_values(bucket["observed_node_keys"], limit=8),
            "observed_priority_names": top_repo_values(bucket["observed_priority_names"], limit=8),
            "top_workload_kinds": [
                {"kind": k, "count": c} for k, c in bucket["workload_kinds"].most_common(8)
            ],
            "confidence_counts": dict(sorted(bucket["confidence_counts"].items())),
            "sample_configuration": bucket["sample_configuration"],
            "examples": bucket["examples"],
        }
        if entry["is_generalizable"]:
            entry["experimental_blueprint"] = build_experimental_blueprint(cid, entry)
        atomic_patterns.append(entry)

    atomic_patterns.sort(
        key=lambda item: (-item["repository_count"], -item["observation_count"], item["canonical_id"])
    )

    composite_profiles: list[dict[str, Any]] = []
    composite_repo_lookup: dict[str, set[str]] = {}
    composite_file_lookup: dict[str, set[str]] = {}

    ordered_composites = sorted(
        composite_buckets.values(),
        key=lambda item: (-len(item["repositories"]), -len(item["files"]), item["pattern_ids"]),
    )
    for idx, cb in enumerate(ordered_composites, start=1):
        profile_id = f"PROFILE-{idx:02d}"
        repos = cb["repositories"]
        files = cb["files"]
        composite_repo_lookup[profile_id] = set(repos)
        composite_file_lookup[profile_id] = set(files)
        composite_profiles.append(
            {
                "profile_id": profile_id,
                "pattern_ids": cb["pattern_ids"],
                "repository_count": len(repos),
                "concrete_repository_count": len(cb["concrete_repositories"]),
                "percentage_of_analyzed_repositories": pct(len(repos), total_analyzed) or 0.0,
                "percentage_of_focus_repositories": pct(len(repos), total_focus_repos) if focus != "all" else None,
                "percentage_of_indexed_repositories": pct(len(repos), total_indexed),
                "file_count": len(files),
                "top_workload_kinds": [
                    {"kind": k, "count": c} for k, c in cb["workload_kinds"].most_common(6)
                ],
                "blueprint": build_composite_blueprint(cb["pattern_ids"]),
                "examples": cb["examples"],
            }
        )

    macro_profiles = [
        {
            "macro_ids": item["macro_ids"],
            "repository_count": len(item["repositories"]),
            "percentage_of_analyzed_repositories": pct(len(item["repositories"]), total_analyzed) or 0.0,
            "percentage_of_indexed_repositories": pct(len(item["repositories"]), total_indexed),
            "file_count": len(item["files"]),
        }
        for item in sorted(
            macro_combo_buckets.values(),
            key=lambda item: (-len(item["repositories"]), -len(item["files"]), item["macro_ids"]),
        )
    ]

    coverage = {
        "focus": focus,
        "focus_label": FOCUS_LABELS[focus],
        "indexed_repositories": total_indexed,
        "analyzed_repositories": total_analyzed,
        "repositories_with_observations": len(
            {
                infer_repository(a, path_repositories, downloaded_dir)
                for a in analyses
                if a.get("observations")
            }
            - {None}
        ),
        "repositories_matching_focus": total_focus_repos,
        "repositories_matching_focus_pct": pct(total_focus_repos, total_analyzed),
        "repositories_with_generalizable_patterns": len(repos_with_generalizable),
        "analyzed_files": len(analyzed_files),
        "files_with_observations": len(files_with_observations),
        "files_matching_focus": len(files_matching_focus),
        "files_with_generalizable_patterns": len(files_with_generalizable),
        "total_observations_all": total_observations_all,
        "total_observations": total_observations_focused,
        "family_drift_corrections": family_corrections,
        "analysis_repository_coverage_pct": pct(total_analyzed, total_indexed),
        "artifact_repository_breakdown": {
            key: len(repos) for key, repos in sorted(artifact_repo_sets.items())
        },
        "artifact_observation_breakdown": dict(sorted(artifact_file_counts.items())),
        "min_repositories_threshold": min_repositories,
    }

    return {
        "coverage": coverage,
        "atomic_patterns": atomic_patterns,
        "composite_profiles": composite_profiles,
        "macro_profiles": macro_profiles,
        "_lookups": {
            "atomic_repos": atomic_repo_lookup,
            "atomic_files": atomic_file_lookup,
            "composite_repos": composite_repo_lookup,
            "composite_files": composite_file_lookup,
        },
    }


# ---------------------------------------------------------------------------
# AI Synthesis Layer (--ai)
# ---------------------------------------------------------------------------

def resolve_api_key(provider: str, explicit_file: Path | None) -> str:
    load_env()
    if explicit_file is not None:
        key_path = explicit_file.expanduser().resolve()
        value = key_path.read_text(encoding="utf-8-sig").strip()
        if not value:
            raise RuntimeError(f"Il file della chiave API è vuoto: {key_path}")
        return value

    script_dir = Path(__file__).resolve().parent
    if provider == "gemini":
        env_val = os.environ.get("GEMINI_K8S_ANALYZE_API_KEY", "").strip()
        if env_val:
            return env_val
        env_val = os.environ.get("GEMINI_API_KEY", "").strip()
        if env_val:
            return env_val
        for candidate in ("gemini_k8s_analyze_key.txt", "gemini_api_key.txt"):
            key_path = script_dir / "keys" / candidate
            if key_path.is_file() and (value := key_path.read_text(encoding="utf-8-sig").strip()):
                return value
        raise RuntimeError("Chiave Gemini non trovata: configura GEMINI_K8S_ANALYZE_API_KEY o GEMINI_API_KEY nel file .env.")

    if provider == "openai":
        return get_secret("OPENAI_API_KEY", "openai_api_key.txt")

    return ""


def response_text(provider: str, payload: dict[str, Any]) -> str:
    if provider == "ollama":
        content = payload.get("message", {}).get("content", "")
    elif provider == "gemini":
        candidates = payload.get("candidates") or []
        parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
        content = "".join(part.get("text", "") for part in parts)
    else:
        choices = payload.get("choices") or []
        content = choices[0].get("message", {}).get("content", "") if choices else ""
    if not isinstance(content, str) or not content.strip():
        raise RuntimeError(f"{provider} ha restituito una risposta vuota")
    return content.strip()


def decode_json_response(text: str) -> dict[str, Any]:
    cleaned = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", text, flags=re.IGNORECASE)
    try:
        result = json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find("{")
        if start < 0:
            raise ValueError("La risposta LLM non contiene un oggetto JSON")
        result, _ = json.JSONDecoder().raw_decode(cleaned[start:])
    if not isinstance(result, dict):
        raise ValueError("La risposta LLM deve essere un oggetto JSON")
    return result


def request_once(
    provider: str,
    model: str,
    base_url: str | None,
    api_key: str,
    system: str,
    user: str,
    timeout: float,
) -> str:
    if provider == "gemini":
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{urllib.parse.quote(model, safe='')}:generateContent"
        )
        headers = {"Content-Type": "application/json", "x-goog-api-key": api_key}
        body = {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": {"temperature": 0.15, "responseMimeType": "application/json"},
        }
    elif provider == "openai":
        url = (base_url or "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        }
        body = {
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.15,
            "response_format": {"type": "json_object"},
        }
    else:
        url = (base_url or "http://localhost:11434").rstrip("/") + "/api/chat"
        headers = {"Content-Type": "application/json"}
        body = {
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "format": "json",
            "stream": False,
            "options": {"temperature": 0.15},
        }

    request = urllib.request.Request(
        url,
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if provider == "gemini":
        candidates = payload.get("candidates") or []
        if candidates and candidates[0].get("finishReason") == "MAX_TOKENS":
            raise GeminiModelLimitError("Gemini ha raggiunto il limite di token in output")
    return response_text(provider, payload)


def gemini_fallback_reason(status: int, detail: str) -> bool:
    message = detail.lower()
    if status in {404, 429, 503}:
        return True
    quota_markers = (
        "resource_exhausted",
        "quota",
        "rate limit",
        "too many requests",
        "requests per",
        "tokens per",
        "token limit",
    )
    context_markers = (
        "context length",
        "maximum tokens",
        "maximum number of tokens",
        "max tokens",
        "token count",
        "too many tokens",
        "prompt is too long",
    )
    return (
        status == 403 and any(marker in message for marker in quota_markers)
    ) or (
        status == 400 and any(marker in message for marker in context_markers)
    )


def call_llm(
    args: argparse.Namespace,
    api_key: str,
    system: str,
    user: str,
) -> tuple[dict[str, Any], str]:
    model_errors: list[str] = []
    for model in args.model_chain:
        for attempt in range(args.retries):
            try:
                text = request_once(
                    args.provider,
                    model,
                    args.base_url,
                    api_key,
                    system,
                    user,
                    args.timeout,
                )
                return decode_json_response(text), model
            except GeminiModelLimitError as error:
                if args.provider != "gemini":
                    raise
                model_errors.append(f"{model}: {error}")
                print(f"Gemini: limite token raggiunto per {model}; passo al fallback.", flush=True)
                break
            except urllib.error.HTTPError as error:
                detail = error.read(1000).decode("utf-8", errors="replace").strip()
                message = f"HTTP {error.code}: {detail or error.reason}"
                if args.provider == "gemini" and gemini_fallback_reason(error.code, detail):
                    model_errors.append(f"{model}: {message}")
                    print(f"Gemini: modello {model} non disponibile o quota esaurita; passo al fallback.", flush=True)
                    break
                retryable = error.code in {408, 429, 500, 502, 503, 504}
                if not retryable or attempt + 1 == args.retries:
                    raise RuntimeError(f"Richiesta a {args.provider} fallita con {model}: {message}") from error
                retry_after = error.headers.get("Retry-After")
                wait = min(float(retry_after), 60.0) if retry_after and retry_after.isdigit() else float(2**attempt)
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError, RuntimeError) as error:
                if attempt + 1 == args.retries:
                    raise RuntimeError(f"Richiesta a {args.provider} fallita con {model}: {error}") from error
                wait = float(2**attempt)
            time.sleep(wait)

    detail = "; ".join(model_errors) or "nessun modello disponibile"
    raise RuntimeError(f"Esauriti i modelli disponibili: {detail}")


def build_ai_payload(aggregated: dict[str, Any]) -> dict[str, Any]:
    atomic_compact = []
    for item in aggregated["atomic_patterns"]:
        atomic_compact.append(
            {
                "canonical_id": item["canonical_id"],
                "category": item["category"],
                "title": item["title"],
                "is_generalizable": item["is_generalizable"],
                "repository_count": item["repository_count"],
                "concrete_repository_count": item["concrete_repository_count"],
                "percentage_of_analyzed_repositories": item["percentage_of_analyzed_repositories"],
                "file_count": item["file_count"],
                "observation_count": item["observation_count"],
                "abstract_params": item["abstract_params"],
                "modifiers": item["modifiers"][:6],
                "observed_topology_keys": item["observed_topology_keys"][:5],
                "observed_max_skews": item["observed_max_skews"][:4],
                "observed_min_domains": item["observed_min_domains"][:4],
                "observed_weights": item["observed_weights"][:4],
                "observed_node_keys": item["observed_node_keys"][:5],
                "observed_priority_names": item["observed_priority_names"][:5],
                "top_workload_kinds": item["top_workload_kinds"][:5],
            }
        )

    composite_compact = [
        {
            "profile_id": item["profile_id"],
            "pattern_ids": item["pattern_ids"],
            "repository_count": item["repository_count"],
            "concrete_repository_count": item["concrete_repository_count"],
            "percentage_of_analyzed_repositories": item["percentage_of_analyzed_repositories"],
            "file_count": item["file_count"],
            "top_workload_kinds": item["top_workload_kinds"][:4],
        }
        for item in aggregated["composite_profiles"][:25]
    ]

    return {
        "coverage": aggregated["coverage"],
        "atomic_patterns": atomic_compact,
        "composite_profiles": composite_compact,
        "macro_profiles": aggregated["macro_profiles"][:15],
    }


def ai_system_prompt(focus: str = "all") -> str:
    focus_clause = (
        f"Concentra l'analisi e il catalogo sperimentale ESCLUSIVAMENTE sull'argomento `{focus}` "
        f"({FOCUS_LABELS.get(focus, focus)}), includendo i profili composti solo per spiegare come `{focus}` "
        "interagisce con eventuali altri vincoli co-occorrenti.\n"
        if focus != "all"
        else ""
    )
    return (
        "Sei un ricercatore esperto di scheduling Kubernetes e progettazione di benchmark sperimentali. "
        "Ricevi statistiche aggregate già calcolate su repository Kubernetes reali. "
        + focus_clause
        + "NON inventare frequenze, repository, o ID inesistenti: devi fare riferimento esclusivamente ai "
        "`canonical_id` e `profile_id` forniti in input, così il sistema potrà ricalcolare in modo esatto le frequenze.\n"
        "Ignora nomi specifici di repository/app (es. caddy, cilium, polaris): generalizza sempre i selettori e i nomi "
        "in segnaposto parametrici (<app>, <zone-a>, <pool-x>).\n"
        "Separa chiaramente configurazioni concrete da esempi di documentazione (es. antarctica-east1, another-node-label-key) "
        "e valori Helm non renderizzati ({{ .Values... }}).\n"
        "Rispondi esclusivamente con JSON valido conforme allo schema richiesto."
    )


def ai_user_prompt(payload: dict[str, Any]) -> str:
    cov = payload["coverage"]
    min_repos = cov["min_repositories_threshold"]
    focus = cov.get("focus", "all")
    focus_line = (
        f"\nFOCUS SELEZIONATO: `{focus}` — {cov.get('focus_label', '')}. "
        f"Analizza e costruisci gli scenari attorno a `{focus}`, coprendo tutte le sue varianti ricorrenti "
        f"e le interazioni principali presenti nei profili composti."
        if focus != "all"
        else ""
    )
    return f"""Analizza questi cluster deterministici estratti da {cov['analyzed_repositories']} repository Kubernetes analizzate
(su {cov['indexed_repositories']} indicizzate) e consolida un catalogo completo di pattern generalizzabili utili per generare scenari sperimentali realistici.{focus_line}

DATI AGGREGATI:
{json.dumps(payload, ensure_ascii=False, indent=2)}

Regole:
1. Copri sistematicamente TUTTI i pattern ricorrenti significativi (>= {min_repos} repository) presenti nell'input{f" per il focus `{focus}`" if focus != "all" else " su tutte le categorie presenti (`TopologySpreadConstraints`, `PodAntiAffinity`, `PodAffinity`, `NodeAffinity`, `PriorityClass`)"} e includi i principali profili composti multi-vincolo presenti in `composite_profiles`, producendo tipicamente 6-18 voci in `pattern_catalog` (in base a quante varianti esistono nel focus).
2. Unisci eventuali `canonical_id` o `profile_id` che rappresentano lo stesso comportamento dello scheduler (es. varianti di naming o chiavi equivalenti, o custom-high/custom-named se equivalenti), ma NON fondere vincoli con comportamento sperimentale diverso (es. DoNotSchedule vs ScheduleAnyway, hostname vs zone, maxSkew=1 vs >1, required vs preferred, preemption sì vs no).
3. Escludi i casi non generalizzabili (schema CRD, template incompleti) dal catalogo sperimentale principale e segnalali nelle limitazioni.
4. Per ogni pattern nel catalogo, specifica `source_atomic_ids` e/o `source_profile_ids` usando ESATTAMENTE gli ID presenti nell'input (non lasciare mai vuoti entrambi gli array).
5. In `generalized_yaml_template`, scrivi YAML Kubernetes completo e sintatticamente valido senza ellissi (`...`) e senza nomi di repository reali (usa segnaposto come `<app>`, `<zone-a>`).
6. Fornisci inoltre una suite sperimentale minima consigliata (`experimental_suite`) con 4-10 scenari che massimizzano la copertura dei pattern osservati{f" per `{focus}`" if focus != "all" else ""}.

Restituisci SOLO JSON con questa struttura:
{{
  "pattern_catalog": [
    {{
      "id": "EXP-01",
      "name": "Nome breve e chiaro del pattern",
      "kind": "atomic | composite",
      "source_atomic_ids": ["..."],
      "source_profile_ids": ["..."],
      "description": "Cosa fa il pattern e perché emerge nei manifest reali",
      "generalized_yaml_template": "Snippet YAML Kubernetes parametrizzato e pronto da istanziare (senza nomi di repo)",
      "experimental_blueprint": {{
        "cluster_topology": "Nodi, zone, etichette, taint, PriorityClass necessari",
        "workload_setup": "Kind, repliche, risorse, parametri chiave da variare",
        "stress_or_trigger": "Condizione sperimentale che mette alla prova il vincolo",
        "expected_scheduler_behavior": "Esito atteso in kube-scheduler (Filter/Score/Preemption/Pending)",
        "metrics_to_collect": ["metrica 1", "metrica 2"]
      }},
      "realism_notes": "Eventuali avvertenze (es. presenza di valori da doc ufficiali o Helm defaults)"
    }}
  ],
  "experimental_suite": [
    {{
      "scenario_name": "Nome scenario",
      "target_pattern_ids": ["EXP-01"],
      "goal": "Obiettivo della prova sperimentale",
      "parameters_sweep": "Parametri da variare (es. repliche 3..8, nodi 3, zone 3)"
    }}
  ],
  "cross_constraint_insights": [
    "Osservazione sintetica sulle combinazioni multi-vincolo più significative"
  ],
  "global_limitations": [
    "Limitazione metodologica o del dataset"
  ]
}}"""


def load_ai_cache(
    cache_path: Path,
    provider: str,
    model: str,
    input_sha256: str,
) -> tuple[dict[str, Any], str] | None:
    if not cache_path.is_file():
        return None
    entries, _ = read_jsonl(cache_path)
    matched = None
    for entry in entries:
        if (
            entry.get("status") == "success"
            and entry.get("report_version") == REPORT_VERSION
            and entry.get("provider") == provider
            and entry.get("model") == model
            and entry.get("input_sha256") == input_sha256
            and isinstance(entry.get("result"), dict)
        ):
            matched = (entry["result"], str(entry.get("effective_model") or model))
    return matched


def ground_ai_synthesis(
    raw_ai: dict[str, Any],
    aggregated: dict[str, Any],
) -> dict[str, Any]:
    """Validate AI output and compute exact deduplicated repo/file counts from source IDs."""
    lookups = aggregated["_lookups"]
    atomic_repos: dict[str, set[str]] = lookups["atomic_repos"]
    atomic_files: dict[str, set[str]] = lookups["atomic_files"]
    composite_repos: dict[str, set[str]] = lookups["composite_repos"]
    composite_files: dict[str, set[str]] = lookups["composite_files"]

    total_analyzed = aggregated["coverage"]["analyzed_repositories"]
    total_indexed = aggregated["coverage"]["indexed_repositories"]

    catalog = raw_ai.get("pattern_catalog")
    if not isinstance(catalog, list):
        raise ValueError("La risposta AI non contiene 'pattern_catalog' come lista")

    grounded_catalog: list[dict[str, Any]] = []
    warnings: list[str] = []

    for idx, entry in enumerate(catalog, start=1):
        if not isinstance(entry, dict):
            continue
        raw_atomic_ids = entry.get("source_atomic_ids") or []
        raw_profile_ids = entry.get("source_profile_ids") or []
        valid_atomic = [str(x) for x in raw_atomic_ids if str(x) in atomic_repos]
        valid_profiles = [str(x) for x in raw_profile_ids if str(x) in composite_repos]

        unknown_ids = [
            str(x)
            for x in [*raw_atomic_ids, *raw_profile_ids]
            if str(x) not in atomic_repos and str(x) not in composite_repos
        ]
        if unknown_ids:
            warnings.append(f"Pattern {entry.get('id', idx)}: ignorati ID inesistenti {unknown_ids}")

        # Union repositories & files across referenced source IDs.
        # For composite patterns referencing source_profile_ids, use profile unions;
        # otherwise use atomic unions (or intersection if explicitly composite without profiles).
        repo_union: set[str] = set()
        file_union: set[str] = set()
        for pid in valid_profiles:
            repo_union.update(composite_repos[pid])
            file_union.update(composite_files[pid])
        if not valid_profiles:
            for aid in valid_atomic:
                repo_union.update(atomic_repos[aid])
                file_union.update(atomic_files[aid])

        repo_count = len(repo_union)
        grounded_catalog.append(
            {
                "id": str(entry.get("id") or f"EXP-{idx:02d}"),
                "name": str(entry.get("name") or f"Pattern {idx}"),
                "kind": str(entry.get("kind") or ("composite" if valid_profiles else "atomic")),
                "source_atomic_ids": valid_atomic,
                "source_profile_ids": valid_profiles,
                "grounded_repository_count": repo_count,
                "grounded_percentage_of_analyzed": round(100.0 * repo_count / total_analyzed, 2) if total_analyzed else 0.0,
                "grounded_percentage_of_indexed": round(100.0 * repo_count / total_indexed, 2) if total_indexed else None,
                "grounded_file_count": len(file_union),
                "description": str(entry.get("description") or ""),
                "generalized_yaml_template": str(entry.get("generalized_yaml_template") or ""),
                "experimental_blueprint": entry.get("experimental_blueprint")
                if isinstance(entry.get("experimental_blueprint"), dict)
                else {},
                "realism_notes": str(entry.get("realism_notes") or ""),
            }
        )

    grounded_catalog.sort(key=lambda item: (-item["grounded_repository_count"], item["id"]))
    return {
        "pattern_catalog": grounded_catalog,
        "experimental_suite": raw_ai.get("experimental_suite")
        if isinstance(raw_ai.get("experimental_suite"), list)
        else [],
        "cross_constraint_insights": raw_ai.get("cross_constraint_insights")
        if isinstance(raw_ai.get("cross_constraint_insights"), list)
        else [],
        "global_limitations": raw_ai.get("global_limitations")
        if isinstance(raw_ai.get("global_limitations"), list)
        else [],
        "grounding_warnings": warnings,
    }


def run_ai_synthesis(
    args: argparse.Namespace,
    aggregated: dict[str, Any],
    output_dir: Path,
) -> tuple[dict[str, Any] | None, str | None, str | None]:
    api_key = resolve_api_key(args.provider, args.api_key_file)
    payload = build_ai_payload(aggregated)
    input_sha256 = hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()
    cache_path = output_dir / "pattern_report_ai_cache.jsonl"

    if not args.no_cache:
        cached = load_ai_cache(cache_path, args.provider, args.model, input_sha256)
        if cached is not None:
            raw_ai, effective_model = cached
            print(f"Sintesi AI recuperata dalla cache ({args.provider}/{effective_model}).", flush=True)
            return ground_ai_synthesis(raw_ai, aggregated), effective_model, None

    print(f"Invio statistiche aggregate a {args.provider} ({args.model})...", flush=True)
    raw_ai, effective_model = call_llm(
        args,
        api_key,
        ai_system_prompt(aggregated["coverage"].get("focus", "all")),
        ai_user_prompt(payload),
    )
    grounded = ground_ai_synthesis(raw_ai, aggregated)
    append_jsonl(
        cache_path,
        {
            "status": "success",
            "report_version": REPORT_VERSION,
            "provider": args.provider,
            "model": args.model,
            "effective_model": effective_model,
            "input_sha256": input_sha256,
            "result": raw_ai,
        },
    )
    return grounded, effective_model, None


# ---------------------------------------------------------------------------
# Markdown Formatting
# ---------------------------------------------------------------------------

def escape_cell(value: Any) -> str:
    return str(value).replace("\r", " ").replace("\n", " ").replace("|", "\\|")


def fmt_pct(value: float | None) -> str:
    return "n/d" if value is None else f"{value:.2f}%"


def render_yaml_or_json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


def build_markdown_report(report: dict[str, Any]) -> str:
    cov = report["coverage"]
    mode = report["mode"]
    focus = cov.get("focus", "all")
    focus_label = cov.get("focus_label", FOCUS_LABELS["all"])
    min_repos = cov["min_repositories_threshold"]
    lines: list[str] = [
        "# Report dei Pattern Ricorrenti e Scenari Sperimentali Kubernetes",
        "",
        f"- Focus analisi: **`{focus}`** ({focus_label})",
        f"- Modalità di generazione: **`{mode}`**"
        + (f" (`{report.get('ai_provider')}` / `{report.get('ai_effective_model')}`)" if mode == "ai" else " (analisi deterministica locale)"),
        f"- Generato: {report['generated_at']}",
        f"- Cartella analisi: `{report['analysis_dir']}`",
        "",
        "## 1. Copertura e qualità del dataset",
        "",
        f"- Repository nell'indice download: **{cov['indexed_repositories']}**" if cov["indexed_repositories"] else "- Indice download non disponibile (percentuali calcolate sulle repository analizzate).",
        f"- Repository con almeno un file analizzato con successo: **{cov['analyzed_repositories']}**"
        + (f" ({fmt_pct(cov['analysis_repository_coverage_pct'])} dell'indice)" if cov["analysis_repository_coverage_pct"] is not None else ""),
    ]
    if focus != "all":
        lines.append(
            f"- Repository con osservazioni pertinenti al focus `{focus}`: **{cov['repositories_matching_focus']}** "
            f"({fmt_pct(cov.get('repositories_matching_focus_pct'))} delle analizzate)"
        )
    lines.extend(
        [
            f"- Repository con almeno un pattern di scheduling generalizzabile{f' (`{focus}`)' if focus != 'all' else ''}: **{cov['repositories_with_generalizable_patterns']}** "
            f"({fmt_pct(round(100.0 * cov['repositories_with_generalizable_patterns'] / cov['analyzed_repositories'], 2) if cov['analyzed_repositories'] else 0.0)} delle analizzate)",
            f"- File analizzati: **{cov['analyzed_files']}** (con osservazioni totali: **{cov['files_with_observations']}**, "
            + (f"pertinenti a `{focus}`: **{cov['files_matching_focus']}**, " if focus != "all" else "")
            + f"con pattern generalizzabili: **{cov['files_with_generalizable_patterns']}**)",
            f"- Osservazioni estratte nel focus: **{cov['total_observations']}**"
            + (f" su **{cov['total_observations_all']}** totali nel dataset" if focus != "all" else "")
            + f" (correzioni automatiche di family da parametri espliciti: **{cov['family_drift_corrections']}**)",
            f"- File con errori di analisi registrati: **{report['analysis_stats']['failed_file_count']}**",
            "",
            "> **Nota metodologica sulle frequenze:** ogni repository viene contata **al massimo una volta** per ciascun pattern atomico o profilo composto, indipendentemente dal numero di file o repliche nella stessa repository. Le percentuali principali usano come denominatore le repository analizzate con successo.",
            "",
        ]
    )

    artifact_repos = cov.get("artifact_repository_breakdown") or {}
    if artifact_repos:
        lines.extend(
            [
                "### Tipologia delle evidenze osservate",
                "",
                "| Origine / Natura dell'evidenza | Repository uniche | Osservazioni |",
                "|---|---:|---:|",
            ]
        )
        obs_counts = cov.get("artifact_observation_breakdown") or {}
        labels = {
            "concrete_static_config": "Configurazione statica concreta (non template/fixture)",
            "helm_values_or_chart": "File/valori Helm o HelmRelease",
            "templated_values": "Contiene template non risolti (`{{ ... }}` / `$VAR`)",
            "doc_or_test_fixture": "Esempio di documentazione o fixture/test (es. `antarctica-east1`)",
            "crd_schema": "Schema CRD (`openAPIV3Schema`)",
        }
        for key, label in labels.items():
            if key in artifact_repos or key in obs_counts:
                lines.append(f"| {label} | {artifact_repos.get(key, 0)} | {obs_counts.get(key, 0)} |")
        lines.append("")

    # AI Consolidated Catalog (if --ai)
    ai_syn = report.get("ai_synthesis")
    if mode == "ai" and isinstance(ai_syn, dict):
        lines.extend(
            [
                "## 2. Catalogo Consolidato AI & Scenari Sperimentali (con frequenze verificate)",
                "",
                "I raggruppamenti semantici e i blueprint sperimentali seguenti sono generati dall'LLM; "
                "**tutti i conteggi e le percentuali di repository sono ricalcolati deterministicamente** dall'unione degli ID sorgente referenziati.",
                "",
                "| ID | Pattern consolidato | Tipo | Repo uniche | % analizzate | % indice | File |",
                "|---|---|---|---:|---:|---:|---:|",
            ]
        )
        for item in ai_syn.get("pattern_catalog", []):
            lines.append(
                f"| `{escape_cell(item['id'])}` | {escape_cell(item['name'])} | {escape_cell(item['kind'])} | "
                f"{item['grounded_repository_count']} | {fmt_pct(item['grounded_percentage_of_analyzed'])} | "
                f"{fmt_pct(item['grounded_percentage_of_indexed'])} | {item['grounded_file_count']} |"
            )
        lines.append("")

        for item in ai_syn.get("pattern_catalog", []):
            bp = item.get("experimental_blueprint") or {}
            lines.extend(
                [
                    f"### {item['id']}: {item['name']}",
                    "",
                    f"- **Frequenza verificata:** **{item['grounded_repository_count']}** repository "
                    f"({fmt_pct(item['grounded_percentage_of_analyzed'])} analizzate"
                    + (f", {fmt_pct(item['grounded_percentage_of_indexed'])} indice" if item["grounded_percentage_of_indexed"] is not None else "")
                    + f"), {item['grounded_file_count']} file",
                    f"- **ID sorgente aggregati:** `{', '.join(item['source_atomic_ids'] + item['source_profile_ids'])}`",
                    f"- **Descrizione:** {item['description']}",
                ]
            )
            if item.get("realism_notes"):
                lines.append(f"- **Note di realismo:** {item['realism_notes']}")
            if item.get("generalized_yaml_template"):
                lines.extend(["- **Template Kubernetes generalizzato:**", "", "```yaml", item["generalized_yaml_template"].strip(), "```"])
            if bp:
                lines.extend(
                    [
                        "- **Blueprint sperimentale:**",
                        f"  - *Topologia cluster:* {bp.get('cluster_topology', 'n/d')}",
                        f"  - *Setup workload:* {bp.get('workload_setup', 'n/d')}",
                        f"  - *Trigger / Stress:* {bp.get('stress_or_trigger', 'n/d')}",
                        f"  - *Comportamento atteso dello scheduler:* {bp.get('expected_scheduler_behavior', 'n/d')}",
                        f"  - *Metriche da raccogliere:* {', '.join(str(m) for m in (bp.get('metrics_to_collect') or [])) or 'n/d'}",
                    ]
                )
            lines.append("")

        suite = ai_syn.get("experimental_suite") or []
        if suite:
            lines.extend(["### Suite sperimentale minima consigliata (AI)", ""])
            for idx, sc in enumerate(suite, start=1):
                if not isinstance(sc, dict):
                    continue
                targets = ", ".join(str(t) for t in (sc.get("target_pattern_ids") or []))
                lines.extend(
                    [
                        f"{idx}. **{sc.get('scenario_name', 'Scenario')}** (`{targets}`)",
                        f"   - *Obiettivo:* {sc.get('goal', 'n/d')}",
                        f"   - *Sweep parametri:* {sc.get('parameters_sweep', 'n/d')}",
                    ]
                )
            lines.append("")

        if ai_syn.get("cross_constraint_insights"):
            lines.extend(["### Insight sulle combinazioni multi-vincolo (AI)", ""])
            lines.extend(f"- {obs}" for obs in ai_syn["cross_constraint_insights"])
            lines.append("")

        if ai_syn.get("grounding_warnings"):
            lines.extend(["### Avvertenze di validazione ID", ""])
            lines.extend(f"- {w}" for w in ai_syn["grounding_warnings"])
            lines.append("")
    elif mode == "ai" and report.get("ai_error"):
        lines.extend(
            [
                "## 2. Sintesi AI non disponibile",
                "",
                f"> Errore durante la chiamata LLM: `{report['ai_error']}`. "
                "Il report prosegue con l'analisi deterministica completa.",
                "",
            ]
        )

    # Atomic Recurring Patterns Section
    sec_num = 3 if mode == "ai" else 2
    recurring_atomic = [
        p for p in report["atomic_patterns"]
        if p["is_generalizable"] and p["repository_count"] >= min_repos
    ]
    rare_or_non_gen = [
        p for p in report["atomic_patterns"]
        if not (p["is_generalizable"] and p["repository_count"] >= min_repos)
    ]

    lines.extend(
        [
            f"## {sec_num}. Pattern atomici ricorrenti{f' — focus `{focus}`' if focus != 'all' else ''} (soglia >= {min_repos} repository)",
            "",
            ("| ID Canonico | Categoria | Descrizione | Repo uniche | Concrete | % analizzate | % su focus | % indice | File | Oss. |"
             if focus != "all"
             else "| ID Canonico | Categoria | Descrizione | Repo uniche | Concrete | % analizzate | % indice | File | Oss. |"),
            ("|---|---|---|---:|---:|---:|---:|---:|---:|---:|"
             if focus != "all"
             else "|---|---|---|---:|---:|---:|---:|---:|---:|"),
        ]
    )
    for p in recurring_atomic:
        focus_cell = f" {fmt_pct(p.get('percentage_of_focus_repositories'))} |" if focus != "all" else ""
        lines.append(
            f"| `{escape_cell(p['canonical_id'])}` | {escape_cell(p['category'])} | {escape_cell(p['title'])} | "
            f"{p['repository_count']} | {p['concrete_repository_count']} | "
            f"{fmt_pct(p['percentage_of_analyzed_repositories'])} |{focus_cell} "
            f"{fmt_pct(p['percentage_of_indexed_repositories'])} | "
            f"{p['file_count']} | {p['observation_count']} |"
        )
    if not recurring_atomic:
        empty_row = (
            "| — | — | Nessun pattern atomico sopra la soglia | 0 | 0 | 0.00% | 0.00% | n/d | 0 | 0 |"
            if focus != "all"
            else "| — | — | Nessun pattern atomico sopra la soglia | 0 | 0 | 0.00% | n/d | 0 | 0 |"
        )
        lines.append(empty_row)
    lines.append("")

    for idx, p in enumerate(recurring_atomic, start=1):
        lines.extend(
            [
                f"### {sec_num}.{idx} `{p['canonical_id']}` — {p['title']}",
                "",
                f"- **Frequenza:** **{p['repository_count']}** repository uniche "
                f"({fmt_pct(p['percentage_of_analyzed_repositories'])} analizzate"
                + (f", {fmt_pct(p['percentage_of_indexed_repositories'])} indice" if p["percentage_of_indexed_repositories"] is not None else "")
                + f"); di cui **{p['concrete_repository_count']}** con valori statici concreti e "
                f"**{p['templated_or_fixture_repository_count']}** in template/fixture/doc.",
                f"- **File / Osservazioni:** {p['file_count']} file, {p['observation_count']} osservazioni.",
            ]
        )
        if p["top_workload_kinds"]:
            kinds_str = ", ".join(f"`{k['kind']}` ({k['count']})" for k in p["top_workload_kinds"])
            lines.append(f"- **Workload/risorse osservate:** {kinds_str}")
        if p["modifiers"]:
            mods_str = ", ".join(f"`{m['value']}` ({m['repository_count']} repo)" for m in p["modifiers"])
            lines.append(f"- **Modificatori e opzioni presenti:** {mods_str}")
        for label, field in (
            ("Valori `topologyKey`", "observed_topology_keys"),
            ("Valori `maxSkew`", "observed_max_skews"),
            ("Valori `minDomains`", "observed_min_domains"),
            ("Pesi (`weight`)", "observed_weights"),
            ("Chiavi `nodeAffinity`", "observed_node_keys"),
            ("Valori `priorityClassName`", "observed_priority_names"),
        ):
            items = p.get(field) or []
            if items:
                formatted = ", ".join(f"`{x['value']}` ({x['repository_count']} repo)" for x in items[:6])
                lines.append(f"- **{label}:** {formatted}")

        bp = p.get("experimental_blueprint") or {}
        if bp:
            lines.extend(
                [
                    "- **Specifiche per scenario sperimentale riproducibile:**",
                    f"  - *Obiettivo:* {bp.get('objective')}",
                    f"  - *Topologia cluster:* {bp.get('cluster_topology')}",
                    f"  - *Trigger/Stress:* {bp.get('trigger_condition')}",
                    f"  - *Comportamento atteso:* {bp.get('expected_behavior')}",
                    f"  - *Metriche:* {', '.join(bp.get('metrics_to_collect') or [])}",
                    "  - *Specifica parametrica di riferimento:*",
                    "",
                    "```json",
                    render_yaml_or_json(bp.get("workload_spec")),
                    "```",
                ]
            )
        lines.append("")

    # Composite Profiles Section
    sec_num += 1
    recurring_composites = [c for c in report["composite_profiles"] if c["repository_count"] >= min_repos]
    lines.extend(
        [
            f"## {sec_num}. Profili composti ricorrenti{f' che coinvolgono `{focus}`' if focus != 'all' else ''} (combinazioni multi-vincolo nello stesso file)",
            "",
            "Questi profili catturano come i vincoli vengono **combinati insieme** su un singolo workload o manifest, "
            "elemento essenziale per generare scenari sperimentali realistici non isolati.",
            "",
            "| Profilo | Combinazione di pattern atomici | Repo uniche | Concrete | % analizzate | % indice | File |",
            "|---|---|---:|---:|---:|---:|---:|",
        ]
    )
    for c in recurring_composites:
        combo = " + ".join(f"`{pid}`" for pid in c["pattern_ids"])
        lines.append(
            f"| `{c['profile_id']}` | {escape_cell(combo)} | {c['repository_count']} | "
            f"{c['concrete_repository_count']} | {fmt_pct(c['percentage_of_analyzed_repositories'])} | "
            f"{fmt_pct(c['percentage_of_indexed_repositories'])} | {c['file_count']} |"
        )
    if not recurring_composites:
        lines.append("| — | Nessuna combinazione sopra la soglia | 0 | 0 | 0.00% | n/d | 0 |")
    lines.append("")

    for c in recurring_composites:
        bp = c["blueprint"]
        lines.extend(
            [
                f"### {c['profile_id']}: {' + '.join(c['pattern_ids'])}",
                "",
                f"- **Frequenza:** **{c['repository_count']}** repository ({fmt_pct(c['percentage_of_analyzed_repositories'])} analizzate), {c['file_count']} file.",
                f"- **Sintesi interazione:** {bp['interaction_summary']}",
                f"- **Topologia consigliata:** {bp['cluster_topology']}",
                f"- **Condizione di stress:** {bp['stress_condition']}",
                f"- **Interazione attesa:** {bp['expected_interaction']}",
                "",
            ]
        )

    # Macro profiles (collapsed variants)
    recurring_macros = [m for m in report["macro_profiles"] if m["repository_count"] >= min_repos]
    if recurring_macros:
        lines.extend(
            [
                "### Archetipi macro di co-occorrenza (varianti accorpate per tipo di vincolo)",
                "",
                "| Archetipo multi-vincolo | Repo uniche | % analizzate | File |",
                "|---|---:|---:|---:|",
            ]
        )
        for m in recurring_macros[:15]:
            combo = " + ".join(f"`{x}`" for x in m["macro_ids"])
            lines.append(
                f"| {escape_cell(combo)} | {m['repository_count']} | "
                f"{fmt_pct(m['percentage_of_analyzed_repositories'])} | {m['file_count']} |"
            )
        lines.append("")

    # Rare / Non-generalizable
    sec_num += 1
    if rare_or_non_gen:
        lines.extend(
            [
                f"## {sec_num}. Pattern rari (< {min_repos} repository) o non generalizzabili",
                "",
                "| ID Canonico | Categoria | Generalizzabile | Repo uniche | Osservazioni |",
                "|---|---|---|---:|---:|",
            ]
        )
        for p in rare_or_non_gen:
            lines.append(
                f"| `{escape_cell(p['canonical_id'])}` | {escape_cell(p['category'])} | "
                f"{'Sì' if p['is_generalizable'] else 'No (CRD/incompleto)'} | "
                f"{p['repository_count']} | {p['observation_count']} |"
            )
        lines.append("")

    # Limitations
    sec_num += 1
    lines.extend(
        [
            f"## {sec_num}. Limiti dell'analisi e avvertenze sperimentali",
            "",
            "- **Analisi statica vs runtime:** la presenza di `topologySpreadConstraints`, `affinity` o `priorityClassName` "
            "in un manifest o in `values.yaml` di un chart Helm non dimostra che il vincolo sia attivo a runtime nel cluster.",
            "- **Bias della query di raccolta:** se il dataset di partenza è stato estratto con una query mirata "
            "(es. `topologySpreadConstraints` + `DoNotSchedule`), le frequenze relative riflettono il campione filtrato e non l'intero ecosistema Kubernetes.",
            "- **Esempi di documentazione e fixture:** i conteggi distinguono esplicitamente le repository con configurazioni concrete "
            "da quelle contenenti placeholder di documentazione (`antarctica-east1`, `another-node-label-key`) o template Helm non risolti.",
            "",
        ]
    )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def main() -> int:
    args = parse_arguments()
    try:
        analysis_dir, downloaded_dir, index_path = resolve_directories(
            args.input_dir, args.download_index
        )
        output_dir = args.output_dir.expanduser().resolve() if args.output_dir else analysis_dir
        path_repositories, inventory = load_download_inventory(index_path)
        analyses, analysis_stats = load_analyses(analysis_dir)
        aggregated = aggregate_dataset(
            analyses,
            path_repositories,
            downloaded_dir,
            inventory,
            args.min_repositories,
            focus=args.focus,
        )
    except (OSError, json.JSONDecodeError, ValueError, FileNotFoundError) as error:
        print(f"Errore durante il caricamento dei dati: {error}", file=sys.stderr)
        return 2

    ai_synthesis: dict[str, Any] | None = None
    ai_effective_model: str | None = None
    ai_error: str | None = None

    if args.use_ai:
        try:
            ai_synthesis, ai_effective_model, ai_error = run_ai_synthesis(
                args, aggregated, output_dir
            )
        except (RuntimeError, ValueError, urllib.error.URLError, OSError) as error:
            ai_error = str(error)
            print(f"Errore nella sintesi AI: {ai_error}", file=sys.stderr)

    # Strip internal set lookups before serializing JSON
    serializable_aggregated = {
        key: value for key, value in aggregated.items() if key != "_lookups"
    }
    report = {
        "report_version": REPORT_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "mode": "ai" if args.use_ai else "no-ai",
        "focus": args.focus,
        "analysis_dir": str(analysis_dir),
        "downloaded_dir": str(downloaded_dir) if downloaded_dir else None,
        "download_inventory": inventory,
        "analysis_stats": analysis_stats,
        **serializable_aggregated,
        "ai_provider": args.provider if args.use_ai else None,
        "ai_requested_model": args.model if args.use_ai else None,
        "ai_effective_model": ai_effective_model,
        "ai_synthesis": ai_synthesis,
        "ai_error": ai_error,
    }

    markdown = build_markdown_report(report)
    md_path = output_dir / f"{args.output_prefix}.md"
    json_path = output_dir / f"{args.output_prefix}.json"
    try:
        atomic_write(json_path, json.dumps(report, ensure_ascii=False, indent=2) + "\n")
        atomic_write(md_path, markdown)
    except OSError as error:
        print(f"Errore durante la scrittura del report: {error}", file=sys.stderr)
        return 2

    cov = report["coverage"]
    recurring_count = sum(
        1 for p in report["atomic_patterns"]
        if p["is_generalizable"] and p["repository_count"] >= args.min_repositories
    )
    recurring_profiles = sum(
        1 for c in report["composite_profiles"]
        if c["repository_count"] >= args.min_repositories
    )
    print(
        f"Report generato ({report['mode']}, focus={args.focus}): {md_path}\n"
        f"JSON salvato: {json_path}\n"
        f"Repository analizzate: {cov['analyzed_repositories']}/{cov['indexed_repositories']}; "
        f"pattern atomici ricorrenti: {recurring_count}; profili composti ricorrenti: {recurring_profiles}"
    )
    return 1 if (args.use_ai and ai_error) else 0


if __name__ == "__main__":
    raise SystemExit(main())
