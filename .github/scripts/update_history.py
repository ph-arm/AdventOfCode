"""Append the current benchmark run to docs/history.json.

Inputs:
  docs/benchmarks.json  this run, written by benchmark.py
  docs/history.json     every previous run, downloaded by the workflow from the
                        `benchmark-history` release (absent on the very first run)
Output:
  docs/history.json     previous runs + this run, uploaded back to the release

Only timings and pass counts are kept, never answers. Running the script twice on
the same benchmarks.json does not add the run twice.

Size: the median of every part is ~95% of a run's entry, and the page only needs it
for the previous run ("vs prev"). So only the last KEEP_PARTS_RUNS runs keep it;
older runs keep their totals (~0.3 KB each), which is all the chart and the runs
table use. The file stays under ~0.6 MB even after 1000 runs.
"""

import json
import os
from pathlib import Path

DOCS = Path(__file__).parents[2] / "docs"
BENCH_FILE = DOCS / "benchmarks.json"
HISTORY_FILE = DOCS / "history.json"
KEEP_PARTS_RUNS = 50


def run_entry(bench: dict) -> dict:
    """Compact summary of one run: totals per year and the median of every part."""
    year_totals: dict[str, float] = {}
    parts: dict[str, dict] = {}
    for year, days in bench.get("years", {}).items():
        ok_ms = [
            info["median_ms"]
            for day in days.values()
            for info in day.values()
            if info.get("status") == "ok"
        ]
        year_totals[year] = round(sum(ok_ms) / 1000, 3)
        parts[year] = {
            day_key: {part_key: info["median_ms"] for part_key, info in day.items()}
            for day_key, day in days.items()
        }

    server = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    sha = os.environ.get("GITHUB_SHA", "")
    run_id = os.environ.get("GITHUB_RUN_ID", "")
    return {
        "generated_utc": bench.get("generated_utc", ""),
        "commit": sha,
        "commit_url": f"{server}/{repo}/commit/{sha}" if repo and sha else "",
        "run_url": f"{server}/{repo}/actions/runs/{run_id}" if repo and run_id else "",
        "python": bench.get("python", ""),
        "runs_per_part": bench.get("runs_per_part", 0),
        "totals": bench.get("totals", {}),
        "year_totals_sec": year_totals,
        "parts_ms": parts,
    }


def main() -> None:
    bench = json.loads(BENCH_FILE.read_text())
    history: dict = {"runs": []}
    if HISTORY_FILE.exists():
        history = json.loads(HISTORY_FILE.read_text())

    entry = run_entry(bench)
    if any(r["generated_utc"] == entry["generated_utc"] for r in history["runs"]):
        print("This run is already in docs/history.json")
    else:
        history["runs"].append(entry)
        print(f"Appended run {entry['generated_utc']}")

    # drop per-part times from all but the most recent runs (see module docstring)
    for old in history["runs"][:-KEEP_PARTS_RUNS]:
        old.pop("parts_ms", None)

    HISTORY_FILE.write_text(json.dumps(history, separators=(",", ":")) + "\n")
    size_kb = HISTORY_FILE.stat().st_size / 1024
    print(
        f"docs/history.json now holds {len(history['runs'])} run(s), {size_kb:.0f} KB"
    )


if __name__ == "__main__":
    main()
