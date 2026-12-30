"""Count scheduling rules in recognizable Kubernetes PodSpec configurations."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError as error:
    raise SystemExit(
        "PyYAML is required. Install project dependencies with: pip install -r requirements.txt"
    ) from error


DATASETS = (
    ("Affinity", "requiredDuringSchedulingIgnoredDuringExecution - sizestamps"),
    ("Topology Spread", "topologySpreadConstraints_DoNotSchedule - sizestamps"),
    ("Priority", "kind_PriorityClass - sizestamps"),
)
FILE_SUFFIXES = {".yaml", ".yml", ".json"}
POD_SPEC_SIGNATURE_KEYS = {
    "containers",
    "initContainers",
    "ephemeralContainers",
    "volumes",
    "tolerations",
    "nodeSelector",
    "serviceAccountName",
    "schedulerName",
    "restartPolicy",
    "hostNetwork",
    "dnsPolicy",
    "imagePullSecrets",
    "securityContext",
    "terminationGracePeriodSeconds",
    "nodeName",
    "hostAliases",
    "dnsConfig",
    "overhead",
    "enableServiceLinks",
}
SCHEDULING_KEYS = {"affinity", "topologySpreadConstraints", "priorityClassName"}
FAMILIES = (
    ("NodeAffinity required nodeSelectorTerms", "node_affinity_required_terms"),
    ("NodeAffinity preferred terms", "node_affinity_preferred_terms"),
    ("PodAffinity required terms", "pod_affinity_required_terms"),
    ("PodAffinity preferred terms", "pod_affinity_preferred_terms"),
    ("PodAntiAffinity required terms", "pod_anti_affinity_required_terms"),
    ("PodAntiAffinity preferred terms", "pod_anti_affinity_preferred_terms"),
)
CSV_FIELDS = (
    "dataset",
    "source_file",
    "document",
    "resource_kind",
    "resource_name",
    "pod_spec_path",
    "node_affinity_required_terms",
    "node_affinity_preferred_terms",
    "pod_affinity_required_terms",
    "pod_affinity_preferred_terms",
    "pod_anti_affinity_required_terms",
    "pod_anti_affinity_preferred_terms",
    "topology_spread_constraints",
    "priority_class_name_present",
)


@dataclass
class DatasetResult:
    label: str
    source_dir: Path
    file_count: int = 0
    parsed_file_count: int = 0
    document_count: int = 0
    parse_failures: list[tuple[str, str]] = field(default_factory=list)
    pod_specs: list[dict[str, Any]] = field(default_factory=list)


def list_length(mapping: Any, key: str) -> int | str | None:
    """Return a list's length, None if absent, or 'unresolved' if not a list."""
    if not isinstance(mapping, dict) or key not in mapping:
        return None
    value = mapping[key]
    return len(value) if isinstance(value, list) else "unresolved"


def nested_list_length(mapping: Any, parent_key: str, list_key: str) -> int | str | None:
    if not isinstance(mapping, dict) or parent_key not in mapping:
        return None
    parent = mapping[parent_key]
    if not isinstance(parent, dict):
        return "unresolved"
    return list_length(parent, list_key)


def is_pod_spec(node: dict[str, Any], path: tuple[str, ...], kind: str | None) -> bool:
    if not path or path[-1] not in {"spec", "podSpec"}:
        return False
    if not SCHEDULING_KEYS.intersection(node):
        return False

    explicit_pod_context = (
        path[-1] == "podSpec"
        or (len(path) > 1 and path[-2] in {"template", "podTemplate"})
        or (path == ("spec",) and kind in {"Pod", "PodTemplate"})
    )
    return explicit_pod_context or bool(POD_SPEC_SIGNATURE_KEYS.intersection(node))


def rule_counts(pod_spec: dict[str, Any]) -> dict[str, int | str | None]:
    affinity = pod_spec.get("affinity")
    if "affinity" in pod_spec and not isinstance(affinity, dict):
        affinity = {"nodeAffinity": "unresolved", "podAffinity": "unresolved", "podAntiAffinity": "unresolved"}
    elif not isinstance(affinity, dict):
        affinity = {}

    node_affinity = affinity.get("nodeAffinity")
    pod_affinity = affinity.get("podAffinity")
    pod_anti_affinity = affinity.get("podAntiAffinity")
    node_affinity = node_affinity if isinstance(node_affinity, dict) else (
        {"requiredDuringSchedulingIgnoredDuringExecution": "unresolved",
         "preferredDuringSchedulingIgnoredDuringExecution": "unresolved"}
        if node_affinity is not None else {}
    )
    pod_affinity = pod_affinity if isinstance(pod_affinity, dict) else (
        {"requiredDuringSchedulingIgnoredDuringExecution": "unresolved",
         "preferredDuringSchedulingIgnoredDuringExecution": "unresolved"}
        if pod_affinity is not None else {}
    )
    pod_anti_affinity = pod_anti_affinity if isinstance(pod_anti_affinity, dict) else (
        {"requiredDuringSchedulingIgnoredDuringExecution": "unresolved",
         "preferredDuringSchedulingIgnoredDuringExecution": "unresolved"}
        if pod_anti_affinity is not None else {}
    )

    return {
        "node_affinity_required_terms": nested_list_length(
            node_affinity, "requiredDuringSchedulingIgnoredDuringExecution", "nodeSelectorTerms"
        ),
        "node_affinity_preferred_terms": list_length(
            node_affinity, "preferredDuringSchedulingIgnoredDuringExecution"
        ),
        "pod_affinity_required_terms": list_length(
            pod_affinity, "requiredDuringSchedulingIgnoredDuringExecution"
        ),
        "pod_affinity_preferred_terms": list_length(
            pod_affinity, "preferredDuringSchedulingIgnoredDuringExecution"
        ),
        "pod_anti_affinity_required_terms": list_length(
            pod_anti_affinity, "requiredDuringSchedulingIgnoredDuringExecution"
        ),
        "pod_anti_affinity_preferred_terms": list_length(
            pod_anti_affinity, "preferredDuringSchedulingIgnoredDuringExecution"
        ),
    }


def add_pod_specs(
    node: Any,
    path: tuple[str, ...],
    kind: str | None,
    name: str | None,
    source_file: str,
    document: int,
    dataset: str,
    output: list[dict[str, Any]],
) -> None:
    if isinstance(node, list):
        for index, value in enumerate(node):
            add_pod_specs(
                value, path + (str(index),), kind, name, source_file, document, dataset, output
            )
        return
    if not isinstance(node, dict):
        return

    resource_kind = node.get("kind") if isinstance(node.get("kind"), str) else kind
    metadata = node.get("metadata")
    resource_name = (
        metadata.get("name")
        if isinstance(metadata, dict) and isinstance(metadata.get("name"), str)
        else name
    )
    if resource_kind == "CustomResourceDefinition":
        return

    if is_pod_spec(node, path, resource_kind):
        output.append(
            {
                "dataset": dataset,
                "source_file": source_file,
                "document": document,
                "resource_kind": resource_kind or "Unknown",
                "resource_name": resource_name or "",
                "pod_spec_path": ".".join(path),
                **rule_counts(node),
                "topology_spread_constraints": list_length(node, "topologySpreadConstraints"),
                "priority_class_name_present": "yes" if "priorityClassName" in node else "no",
            }
        )

    for key, value in node.items():
        add_pod_specs(
            value,
            path + (str(key),),
            resource_kind,
            resource_name,
            source_file,
            document,
            dataset,
            output,
        )


def scan_dataset(label: str, folder_name: str, data_dir: Path) -> DatasetResult:
    source_dir = data_dir / folder_name / "downloaded_files"
    if not source_dir.is_dir():
        raise FileNotFoundError(f"Downloaded-files directory not found: {source_dir}")

    result = DatasetResult(label=label, source_dir=source_dir)
    files = sorted(
        (
            path for path in source_dir.rglob("*")
            if path.is_file() and path.suffix.lower() in FILE_SUFFIXES
        ),
        key=lambda path: path.as_posix().casefold(),
    )
    result.file_count = len(files)

    for file_path in files:
        relative_path = file_path.relative_to(source_dir).as_posix()
        try:
            text = file_path.read_text(encoding="utf-8-sig")
            documents = list(yaml.safe_load_all(text))
            result.parsed_file_count += 1
            result.document_count += sum(document is not None for document in documents)
            for document_index, document in enumerate(documents, start=1):
                if document is None:
                    continue
                add_pod_specs(
                    document,
                    (),
                    None,
                    None,
                    relative_path,
                    document_index,
                    label,
                    result.pod_specs,
                )
        except (OSError, UnicodeError, yaml.YAMLError) as error:
            result.parse_failures.append((relative_path, type(error).__name__))

    return result


def rule_distribution(pod_specs: list[dict[str, Any]], field_name: str) -> Counter[str]:
    distribution: Counter[str] = Counter()
    for pod_spec in pod_specs:
        value = pod_spec[field_name]
        if value is None:
            distribution["not declared"] += 1
        elif value == "unresolved":
            distribution["unresolved"] += 1
        elif value == 0:
            distribution["empty list"] += 1
        elif value == 1:
            distribution["1 term"] += 1
        else:
            distribution["2+ terms"] += 1
    return distribution


def affinity_observation_coverage(result: DatasetResult) -> dict[str, int] | None:
    analysis_path = result.source_dir.parent / "downloaded_files_analysis" / "analyses.json"
    if not analysis_path.is_file():
        return None

    analyses = json.loads(analysis_path.read_text(encoding="utf-8"))
    if not isinstance(analyses, list):
        raise ValueError(f"Expected a list of analysis records in {analysis_path}")

    observed_files: set[str] = set()
    observation_count = 0
    for record in analyses:
        if not isinstance(record, dict):
            continue
        relative_path = record.get("relative_path")
        observations = record.get("observations")
        if not isinstance(relative_path, str) or not isinstance(observations, list):
            continue
        for observation in observations:
            if isinstance(observation, dict) and observation.get("family") == "pod_affinity_required":
                observed_files.add(relative_path)
                observation_count += 1

    parsed_counts = [
        pod_spec
        for pod_spec in result.pod_specs
        if isinstance(pod_spec["pod_affinity_required_terms"], int)
        and pod_spec["pod_affinity_required_terms"] > 0
    ]
    mapped_files = {pod_spec["source_file"] for pod_spec in parsed_counts}
    failed_files = {path for path, _ in result.parse_failures}
    matched_specs = [
        pod_spec for pod_spec in parsed_counts if pod_spec["source_file"] in observed_files
    ]
    return {
        "observations": observation_count,
        "observed_files": len(observed_files),
        "matched_files": len(observed_files & mapped_files),
        "matched_pod_specs": len(matched_specs),
        "matched_terms": sum(
            pod_spec["pod_affinity_required_terms"] for pod_spec in matched_specs
        ),
        "unparsed_observed_files": len(observed_files & failed_files),
        "unmapped_parsed_files": len(observed_files - mapped_files - failed_files),
        "raw_only_files": len(mapped_files - observed_files),
    }


def markdown_report(results: list[DatasetResult]) -> str:
    lines = [
        "# Conteggio dei vincoli per configurazione PodSpec",
        "",
        "Analisi locale dei file YAML/JSON scaricati. Ogni riga rappresenta un PodSpec "
        "riconosciuto nel manifest, non una replica o un pod in esecuzione.",
        "",
        "I campi `requiredDuringSchedulingIgnoredDuringExecution` di PodAffinity e "
        "PodAntiAffinity sono contati come termini; per NodeAffinity si contano i "
        "`nodeSelectorTerms` (rami alternativi) e i termini preferred. I valori non "
        "parsabili o templated sono `unresolved` e non vengono stimati.",
        "",
        "## Copertura",
        "",
        "| Dataset | File YAML/JSON | File parsati | File non parsabili | Documenti | PodSpec individuati |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for result in results:
        lines.append(
            f"| {result.label} | {result.file_count} | {result.parsed_file_count} | "
            f"{len(result.parse_failures)} | {result.document_count} | {len(result.pod_specs)} |"
        )

    for result in results:
        lines.extend(
            [
                "",
                f"## {result.label}",
                "",
                "Frequenza per famiglia, considerando tutti i PodSpec individuati nel dataset. "
                "Le colonne descrivono il numero di termini in ciascun PodSpec.",
                "",
                "| Famiglia | Non dichiarata | Lista vuota | 1 termine | 2+ termini | Non risolvibile | Termini contati |",
                "|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for label, field_name in FAMILIES:
            distribution = rule_distribution(result.pod_specs, field_name)
            counted_terms = sum(
                value for pod_spec in result.pod_specs
                if isinstance((value := pod_spec[field_name]), int)
            )
            lines.append(
                f"| {label} | {distribution['not declared']} | {distribution['empty list']} | "
                f"{distribution['1 term']} | {distribution['2+ terms']} | "
                f"{distribution['unresolved']} | {counted_terms} |"
            )

        kind_counts = Counter(row["resource_kind"] for row in result.pod_specs)
        lines.extend(
            [
                "",
                "### Tipi di workload",
                "",
                "| Tipo | PodSpec individuati |",
                "|---|---:|",
            ]
        )
        lines.extend(
            f"| {kind} | {count} |"
            for kind, count in sorted(kind_counts.items(), key=lambda item: (-item[1], item[0].casefold()))
        )
        if result.parse_failures:
            lines.extend(
                [
                    "",
                    f"File esclusi perché non parsabili: **{len(result.parse_failures)}**. "
                    "I relativi workload e termini non sono inclusi nei conteggi.",
                ]
            )

    affinity_result = next((result for result in results if result.label == "Affinity"), None)
    coverage = affinity_observation_coverage(affinity_result) if affinity_result else None
    if coverage:
        lines.extend(
            [
                "",
                "## PodAffinity Required: confronto con l'estrazione AI",
                "",
                f"Il report AI contiene {coverage['observations']} osservazioni in "
                f"{coverage['observed_files']} file. Il parser ha associato a un PodSpec "
                f"esplicito {coverage['matched_terms']} termini Required in "
                f"{coverage['matched_pod_specs']} PodSpec distribuiti in "
                f"{coverage['matched_files']} file tra quelli osservati dall'AI.",
                "",
                f"Dei file AI non associati: {coverage['unparsed_observed_files']} non sono "
                f"stati parsati e {coverage['unmapped_parsed_files']} sono parsabili, ma "
                "non hanno un PodSpec riconosciuto dal criterio strutturale. "
                f"Il parser ha inoltre trovato {coverage['raw_only_files']} file con "
                "termini Required non presenti tra le osservazioni AI.",
                "",
                "Questo confronto mostra che il conteggio per PodSpec è un sottoinsieme "
                "verificabile, non un totale completo dei pattern inferiti dal report AI.",
            ]
        )

    lines.extend(
        [
            "",
            "## Limiti",
            "",
            "- Il conteggio riguarda solo i file scaricati e parsabili, non tutti i manifest "
            "dei repository analizzati né l'intero ecosistema Kubernetes.",
            "- Helm values e template non renderizzati possono non esporre una struttura "
            "PodSpec riconoscibile; i casi non parsabili sono esclusi e conteggiati nella "
            "sezione Copertura.",
            "- I custom resource sono inclusi quando presentano un PodSpec riconoscibile "
            "dalla struttura o dai campi standard; la semantica runtime del CRD non è dedotta.",
            "- Una configurazione PodSpec può rappresentare un template condiviso da molte "
            "repliche. Il report conta definizioni, non pod runtime.",
            "- I dataset possono contenere lo stesso repository o manifest; i risultati "
            "restano separati e non vanno sommati.",
            "",
            "Il dettaglio per singolo PodSpec, con file sorgente, tipo/nome della risorsa, "
            "percorso e conteggi, è nel CSV associato.",
            "",
        ]
    )
    return "\n".join(lines)


def write_csv(results: list[DatasetResult], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for result in results:
            for pod_spec in result.pod_specs:
                writer.writerow(pod_spec)


def parse_arguments() -> argparse.Namespace:
    default_data_dir = Path(__file__).resolve().parent / "data"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=default_data_dir)
    parser.add_argument("--output-dir", type=Path, default=default_data_dir)
    return parser.parse_args()


def main() -> int:
    args = parse_arguments()
    try:
        results = [
            scan_dataset(label, folder_name, args.data_dir)
            for label, folder_name in DATASETS
        ]
    except FileNotFoundError as error:
        print(error, file=sys.stderr)
        return 1

    args.output_dir.mkdir(parents=True, exist_ok=True)
    report_path = args.output_dir / "workload_scheduling_detail.md"
    csv_path = args.output_dir / "workload_scheduling_detail.csv"
    report_path.write_text(markdown_report(results), encoding="utf-8")
    write_csv(results, csv_path)

    print(f"Report scritto: {report_path}")
    print(f"Dettaglio per PodSpec scritto: {csv_path}")
    for result in results:
        if result.parse_failures:
            print(
                f"Attenzione: {result.label}: {len(result.parse_failures)} file non parsabili "
                f"su {result.file_count}.",
                file=sys.stderr,
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
