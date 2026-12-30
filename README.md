# Kubernetes Constraints Patterns Analysis

This project studies Kubernetes scheduling configurations in public GitHub
repositories, focusing on hard constraints and related scheduling patterns:

- Affinity
- Topology spread constraints
- Priority classes

The collected examples help identify recurring patterns and inform
experimental scenarios for Kubernetes scheduling.

## Main scripts

### Search for candidate repositories

`search_code_partitioned.py` searches GitHub code for the supplied keywords,
partitioning results by file size to reduce GitHub API limits (with a general limit of 380 Kb for each file).
It creates a directory named after the query and writes a candidate CSV plus a resumable
search state inside it.

```powershell
python search_code_partitioned.py affinity
python search_code_partitioned.py "topologySpreadConstraints"
python search_code_partitioned.py "priorityClassName"
```

A GitHub token must be available through `GITHUB_TOKEN` in `.env` or in
`keys\token.txt`.

### Filter repository metadata

`filter_repos_scripts/filter.py` applies repository quality and bias filters,
then writes a CSV next to the input file by adding `_filtered` to the name.

```powershell
python filter_repos_scripts/filter.py candidates_repos_affinity.csv
```

`filter_repos_scripts/values_distribution.py` prints repository distribution
statistics for stars, lifetime, and recent activity.

```powershell
python filter_repos_scripts/values_distribution.py candidates_repos_affinity_filtered.csv
```

### Download matched files

`download_files.py` downloads the `matched_file` entries listed in a repository
CSV. Files are saved in `downloaded_files` next to the CSV, unless
`--output-dir` is used. It also keeps an append-only JSONL download index.

```powershell
python download_files.py candidates_repos_affinity_filtered.csv
python download_files.py candidates_repos_affinity_filtered.csv --output-dir data\affinity_downloaded
```

Optional arguments include `--timeout`, `--delay`, and `--index-file`.

### Extract scheduling patterns

`extractPatterns_fromFiles_llm.py` extracts recognizable scheduling
configurations from downloaded YAML/JSON files and classifies them. Use Gemini
or OpenAI for cloud analysis, or Ollama for local analysis.

```powershell
# Local, rule-based candidates only
python extractPatterns_fromFiles_llm.py data\affinity_downloaded --dry-run --allow-cloud 0

# Gemini analysis
python extractPatterns_fromFiles_llm.py data\affinity_downloaded --provider gemini

# Ollama analysis
python extractPatterns_fromFiles_llm.py data\affinity_downloaded --provider ollama
```

### Generate an experimental report

`pattern_analysis_report.py` aggregates extracted analyses into Markdown and
JSON reports. It supports deterministic local generation and optional AI
synthesis.

```powershell
python pattern_analysis_report.py data\affinity_downloaded_analysis --no-ai --focus affinity
python pattern_analysis_report.py data\affinity_downloaded_analysis --ai --focus affinity
```

Use `--focus all|affinity|topology|priority`, `--output-dir`,
`--output-prefix`, `--min-repositories`, `--provider`, `--model`, and
`--no-cache` to customize the report.

### Count PodSpec scheduling terms

`analyze_workload_scheduling.py` scans the datasets configured in `data`, counts
recognizable scheduling terms, and writes `workload_scheduling_detail.md` plus
`workload_scheduling_detail.csv`.

```powershell
python analyze_workload_scheduling.py
python analyze_workload_scheduling.py --data-dir data --output-dir data
```

It requires PyYAML. The report distinguishes concrete PodSpec counts from
unparsed files, Helm values, and configurations that cannot be tied to a
workload template.

### Tests

`tests/test_analyze_workload_scheduling.py` verifies the scheduling analysis
helpers used by `analyze_workload_scheduling.py`.
It checks that these helpers remain correct after changes to the analysis
script.

Run the test suite with:

  ```powershell
  python -m unittest tests/test_analyze_workload_scheduling.py
  ```
