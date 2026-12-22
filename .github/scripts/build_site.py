"""Build the GitHub Pages site from benchmarks.json and history.json.

Python only prepares the data; all markup lives in .github/site/index.html.j2 and
all styling in .github/site/style.css. The page shows, newest year first (only the
latest year expanded):
  - median solution time per day and part, with the change vs. the previous run
  - a chart of the total time per year over all recorded runs
  - a table of the most recent runs
Puzzle answers are never read or shown; only timings and a verification badge.
history.json is optional: without it (e.g. a local run) the page shows this run only.

Usage:
  python .github/scripts/build_site.py                      # docs/ -> docs/
  python .github/scripts/build_site.py --data DIR --out DIR # e.g. the CI sample
"""

import argparse
import json
import math
import shutil
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

ROOT = Path(__file__).parents[2]
SITE = ROOT / ".github" / "site"  # index.html.j2 + style.css

# one colour per year in the history chart, newest year first (Solarized, like p-a.dev)
YEAR_COLORS = ["#268bd2", "#2aa198", "#f60", "#6c71c4", "#d33682", "#b58900", "#859900"]
# timing noise on CI runners: smaller changes are shown as "about the same"
TREND_MIN_PCT = 10
TREND_MIN_MS = 1
RECENT_RUNS = 15
# chart geometry (SVG user units)
CHART_W, CHART_H = 880, 260
CHART_LEFT, CHART_RIGHT, CHART_TOP, CHART_BOTTOM = 64, 16, 12, 30


def fmt_ms(ms: float) -> str:
    if ms < 1:
        return f"{ms:.3f} ms"
    if ms < 1000:
        return f"{ms:.2f} ms"
    return f"{ms / 1000:.2f} s"


def day_num(day_key: str) -> str:
    return day_key.removeprefix("day_").lstrip("0") or "0"


def year_label(year_name: str) -> str:
    return year_name.replace("AdventOfCode", "")


def trend(cur_ms: float, prev_ms: float | None) -> dict:
    """Change vs. the previous run, rendered by the template's trend() macro."""
    if prev_ms is None:
        return {"kind": "none"}
    diff = cur_ms - prev_ms
    pct = diff / prev_ms * 100 if prev_ms > 0 else 0.0
    title = f"previous run: {fmt_ms(prev_ms)}"
    if abs(diff) < TREND_MIN_MS or abs(pct) < TREND_MIN_PCT:
        return {"kind": "flat", "title": title}
    return {"kind": "faster" if diff < 0 else "slower", "pct": abs(pct), "title": title}


def previous_run(runs: list[dict], current_utc: str) -> dict | None:
    """Latest recorded run other than the current one."""
    older = [r for r in runs if r.get("generated_utc") != current_utc]
    return older[-1] if older else None


def year_blocks(years: dict, prev: dict | None) -> list[dict]:
    """One block per year, newest first, with a row per part."""
    max_ms = max(
        (
            i["median_ms"]
            for d in years.values()
            for p in d.values()
            for i in p.values()
        ),
        default=1.0,
    )
    log_max = math.log10(max_ms + 1) or 1.0
    prev_parts = prev.get("parts_ms", {}) if prev else {}
    prev_totals = prev.get("year_totals_sec", {}) if prev else {}

    blocks: list[dict] = []
    for year_name in sorted(years, reverse=True):
        rows: list[dict] = []
        for day_key in sorted(years[year_name]):
            for part_key in sorted(years[year_name][day_key]):
                info = years[year_name][day_key][part_key]
                ms = info["median_ms"]
                prev_ms = prev_parts.get(year_name, {}).get(day_key, {}).get(part_key)
                rows.append(
                    {
                        "day": day_num(day_key),
                        "part": part_key.removeprefix("part_"),
                        "median_ms": ms,
                        "min_ms": info["min_ms"],
                        "max_ms": info["max_ms"],
                        "status": info.get("status", "ok"),
                        "trend": trend(ms, prev_ms),
                        # log scale so sub-millisecond and multi-second bars both show
                        "bar_pct": round(
                            max(2.0, math.log10(ms + 1) / log_max * 100), 1
                        ),
                        "bar_class": "bar slow"
                        if ms >= 5000
                        else "bar warn"
                        if ms >= 1000
                        else "bar",
                    }
                )
        ok_rows = [r for r in rows if r["status"] == "ok"]
        total_ms = sum(r["median_ms"] for r in ok_rows)
        prev_total = prev_totals.get(year_name)
        blocks.append(
            {
                "label": year_label(year_name),
                "ok": len(ok_rows),
                "count": len(rows),
                "total_ms": total_ms,
                "trend": trend(total_ms, prev_total * 1000 if prev_total else None),
                "rows": rows,
            }
        )
    return blocks


def chart_data(runs: list[dict]) -> dict | None:
    """Coordinates for the SVG chart: total time per year (log scale) per run."""
    values = [v for r in runs for v in r.get("year_totals_sec", {}).values() if v > 0]
    if not values:
        return None
    lo = 10 ** math.floor(math.log10(min(values)))
    hi = 10 ** math.ceil(math.log10(max(values)))
    if hi <= lo:
        hi = lo * 10
    plot_w = CHART_W - CHART_LEFT - CHART_RIGHT
    plot_h = CHART_H - CHART_TOP - CHART_BOTTOM

    def x(i: int) -> float:
        if len(runs) == 1:
            return round(CHART_LEFT + plot_w / 2, 1)
        return round(CHART_LEFT + i * plot_w / (len(runs) - 1), 1)

    def y(sec: float) -> float:
        frac = (math.log10(sec) - math.log10(lo)) / (math.log10(hi) - math.log10(lo))
        return round(CHART_TOP + (1 - frac) * plot_h, 1)

    # horizontal gridlines at every power of ten
    grid = []
    exp = round(math.log10(lo))
    while 10**exp <= hi * 1.0001:
        sec = 10.0**exp
        label = f"{sec:g} s" if sec >= 1 else f"{sec * 1000:g} ms"
        grid.append({"y": y(sec), "label": label})
        exp += 1

    # date labels under the first and last run
    x_labels = [{"x": x(0), "anchor": "start", "text": runs[0]["generated_utc"][:10]}]
    if len(runs) > 1:
        x_labels.append(
            {
                "x": x(len(runs) - 1),
                "anchor": "end",
                "text": runs[-1]["generated_utc"][:10],
            }
        )

    year_names = sorted(
        {y for r in runs for y in r.get("year_totals_sec", {})}, reverse=True
    )
    series = []
    for k, year_name in enumerate(year_names):
        points = [
            {
                "x": x(i),
                "y": y(r["year_totals_sec"][year_name]),
                "date": r["generated_utc"],
                "ms": r["year_totals_sec"][year_name] * 1000,
            }
            for i, r in enumerate(runs)
            if r.get("year_totals_sec", {}).get(year_name, 0) > 0
        ]
        series.append(
            {
                "label": year_label(year_name),
                "color": YEAR_COLORS[k % len(YEAR_COLORS)],
                "points": points,
            }
        )
    return {
        "width": CHART_W,
        "height": CHART_H,
        "left": CHART_LEFT,
        "right": CHART_W - CHART_RIGHT,
        "grid": grid,
        "x_labels": x_labels,
        "series": series,
    }


def recent_runs(runs: list[dict]) -> list[dict]:
    """The last RECENT_RUNS runs, newest first."""
    table = []
    start = max(0, len(runs) - RECENT_RUNS)
    for index in range(len(runs) - 1, start - 1, -1):
        r = runs[index]
        prev = runs[index - 1] if index > 0 else None
        # sum of the per-year totals, so the table agrees with the chart
        total_ms = sum(r.get("year_totals_sec", {}).values()) * 1000
        prev_ms = sum(prev.get("year_totals_sec", {}).values()) * 1000 if prev else None
        totals = r.get("totals", {})
        table.append(
            {
                "date": r.get("generated_utc", "").replace("T", " ").removesuffix("Z"),
                "sha": r.get("commit", "")[:7],
                "commit_url": r.get("commit_url", ""),
                "run_url": r.get("run_url", ""),
                "verified": totals.get("verified", 0),
                "parts": totals.get("parts", 0),
                "total_ms": total_ms,
                "trend": trend(total_ms, prev_ms),
            }
        )
    return table


def build_context(data: dict, runs: list[dict]) -> dict:
    years: dict = data.get("years", {})
    totals: dict = data.get("totals", {})
    prev = previous_run(runs, data.get("generated_utc", ""))
    flat = [
        (year_name, day_key, part_key, info)
        for year_name, day_map in years.items()
        for day_key, part_map in day_map.items()
        for part_key, info in part_map.items()
    ]
    slowest = sorted(flat, key=lambda t: t[3]["median_ms"], reverse=True)[:5]
    return {
        "chips": [
            f"{totals.get('parts', 0)} parts",
            f"{totals.get('verified', 0)} verified",
            f"median of {data.get('runs_per_part', '')} runs",
            f"~{totals.get('median_sum_sec', 0):.1f}s total",
            f"Python {data.get('python', '')}",
            f"{len(runs)} runs recorded" if runs else "no history yet",
        ],
        "runs_count": len(runs),
        "chart": chart_data(runs),
        "has_previous": prev is not None,
        "trend_min_pct": TREND_MIN_PCT,
        "trend_min_ms": TREND_MIN_MS,
        "years": year_blocks(years, prev),
        "recent_runs": recent_runs(runs),
        "slowest": [
            {
                "ms": info["median_ms"],
                "label": f"{year_label(y)} Day {day_num(d)} {p.replace('part_', 'Part ')}",
            }
            for y, d, p, info in slowest
        ],
        "generated": data.get("generated_utc", ""),
        "runs_per_part": data.get("runs_per_part", ""),
        "python": data.get("python", ""),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "--data",
        type=Path,
        default=ROOT / "docs",
        help="folder with benchmarks.json (+ optional history.json)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "docs",
        help="folder to write index.html and style.css to",
    )
    args = parser.parse_args()

    data = json.loads((args.data / "benchmarks.json").read_text())
    history_file = args.data / "history.json"
    runs = (
        json.loads(history_file.read_text()).get("runs", [])
        if history_file.exists()
        else []
    )

    env = Environment(
        loader=FileSystemLoader(SITE),
        autoescape=select_autoescape(["html", "j2"]),
        undefined=StrictUndefined,  # a typo in the template fails the build
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["ms"] = fmt_ms
    context = build_context(data, runs)

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "index.html").write_text(
        env.get_template("index.html.j2").render(context)
    )
    shutil.copy(SITE / "style.css", args.out / "style.css")
    # keep the JSON downloads next to the page when building elsewhere (e.g. CI sample)
    if args.out.resolve() != args.data.resolve():
        for name in ("benchmarks.json", "history.json"):
            if (args.data / name).exists():
                shutil.copy(args.data / name, args.out / name)

    parts = sum(len(rows["rows"]) for rows in context["years"])
    print(
        f"Built {args.out / 'index.html'} ({len(context['years'])} years, {parts} parts, "
        f"{len(runs)} runs in history)"
    )


if __name__ == "__main__":
    main()
