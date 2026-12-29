# Kubernetes Constraints Patterns Analysis

This project studies Kubernetes scheduling configurations in public GitHub
repositories, focusing on hard constraints and related scheduling patterns:

- Affinity
- Topology spread constraints
- Priority classes

The collected examples help identify recurring patterns and inform
experimental scenarios for Kubernetes scheduling.

## Main scripts

- `search_code_partitioned.py` searches GitHub code by query, partitioning
  results by file size to find candidate repositories.
- `download_files.py` downloads files matched in a repository CSV.
- `filter_repos_scripts/filter.py` filters repository datasets by metadata and
  writes a `_filtered.csv` file.
- `filter_repos_scripts/values_distribution.py` summarizes repository stars,
  lifetime, and recent activity.
- `extractPatterns_fromFiles_llm.py` analyzes downloaded files and classifies
  Kubernetes scheduling patterns, optionally using an LLM.
- `pattern_analysis_report.py` aggregates analysis results into reports and can
  optionally use an LLM to consolidate patterns and propose scenarios.
