"""Build a static GitHub Pages site from docs/benchmarks.json and docs/history.json.

Renders, newest year first (only the latest year expanded):
  - median solution time per day and part, with the change vs. the previous run
  - a chart of the total time per year over all recorded runs
  - a table of the most recent runs
Puzzle answers are never read or shown; only timings and a verification badge.
benchmarks.json and history.json sit next to index.html so they stay downloadable.
history.json is optional: without it (e.g. a local run) the page shows this run only.
"""

import json
import math
from collections.abc import Callable
from pathlib import Path

DOCS = Path(__file__).parents[2] / "docs"
BENCH_FILE = DOCS / "benchmarks.json"
HISTORY_FILE = DOCS / "history.json"

STAR = "&#11088;"
MARKS = {"ok": "&#10003;", "fail": "&#10007;", "timeout": "&#8987;", "skip": "&#8211;"}
# one colour per year in the history chart, newest year first
YEAR_COLORS = [
    "#ffff66",
    "#44dd77",
    "#58a6ff",
    "#e3b341",
    "#d2a8ff",
    "#ff7b72",
    "#79c0ff",
]
# timing noise on CI runners: smaller changes are shown as "about the same"
TREND_MIN_PCT = 10.0
TREND_MIN_MS = 1.0
RECENT_RUNS = 15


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


def trend_cell(cur_ms: float, prev_ms: float | None) -> str:
    """Change vs. the previous run: green when faster, red when slower."""
    if prev_ms is None:
        return '<td class="trend flat" title="no previous run">&ndash;</td>'
    diff = cur_ms - prev_ms
    pct = diff / prev_ms * 100 if prev_ms > 0 else 0.0
    title = f"previous run: {fmt_ms(prev_ms)}"
    if abs(diff) < TREND_MIN_MS or abs(pct) < TREND_MIN_PCT:
        return f'<td class="trend flat" title="{title}">&asymp;</td>'
    arrow, cls = ("&#9660;", "faster") if diff < 0 else ("&#9650;", "slower")
    return f'<td class="trend {cls}" title="{title}">{arrow} {abs(pct):.0f}%</td>'


def load() -> tuple[dict, list[dict]]:
    data: dict = json.loads(BENCH_FILE.read_text())
    runs: list[dict] = []
    if HISTORY_FILE.exists():
        runs = json.loads(HISTORY_FILE.read_text()).get("runs", [])
    return data, runs


def previous_run(runs: list[dict], current_utc: str) -> dict | None:
    """Latest recorded run other than the current one."""
    older = [r for r in runs if r.get("generated_utc") != current_utc]
    return older[-1] if older else None


def year_sections(
    years: dict, prev: dict | None, bar: Callable[[float], tuple[float, str]]
) -> str:
    prev_parts = prev.get("parts_ms", {}) if prev else {}
    prev_totals = prev.get("year_totals_sec", {}) if prev else {}
    sections: list[str] = []
    for index, year_name in enumerate(sorted(years, reverse=True)):
        rows: list[str] = []
        total_ms = 0.0
        ok = count = 0
        for day_key in sorted(years[year_name]):
            for part_key in sorted(years[year_name][day_key]):
                info = years[year_name][day_key][part_key]
                ms = info["median_ms"]
                status = info.get("status", "ok")
                count += 1
                if status == "ok":
                    ok += 1
                    total_ms += ms
                prev_ms = prev_parts.get(year_name, {}).get(day_key, {}).get(part_key)
                rng = f"{fmt_ms(info['min_ms'])} &ndash; {fmt_ms(info['max_ms'])}"
                pct, cls = bar(ms)
                rows.append(
                    f'<tr class="s-{status}">'
                    f'<td class="day">Day {day_num(day_key)}</td>'
                    f"<td>{part_key.replace('part_', 'Part ')}</td>"
                    f'<td class="time">{fmt_ms(ms)}</td>'
                    f"{trend_cell(ms, prev_ms)}"
                    f'<td class="range">{rng}</td>'
                    f'<td class="barcell"><span class="{cls}" '
                    f'style="width:{pct:.1f}%"></span></td>'
                    f'<td class="status">{MARKS.get(status, "")}</td>'
                    "</tr>"
                )
        prev_total = prev_totals.get(year_name)
        year_trend = trend_cell(total_ms, prev_total * 1000 if prev_total else None)
        year_trend = year_trend.replace("<td", "<span").replace("</td>", "</span>")
        open_attr = " open" if index == 0 else ""
        sections.append(
            f'<details class="year"{open_attr}><summary>'
            f'<span class="ytitle">{STAR} {year_label(year_name)}</span>'
            f'<span class="ymeta">{ok}/{count} &#10003; &middot; '
            f"{fmt_ms(total_ms)} total {year_trend}</span></summary>"
            "<table><thead><tr>"
            "<th>Day</th><th>Part</th><th>Median</th><th>vs prev</th><th>Range</th>"
            '<th class="barhead">Relative</th><th>OK</th>'
            f"</tr></thead><tbody>{''.join(rows)}</tbody></table></details>"
        )
    return "".join(sections)


def history_chart(runs: list[dict]) -> str:
    """Inline SVG: total time per year (log scale) for every recorded run."""
    year_names = sorted(
        {y for r in runs for y in r.get("year_totals_sec", {})}, reverse=True
    )
    values = [
        v for r in runs for v in r.get("year_totals_sec", {}).values() if v and v > 0
    ]
    if not runs or not values:
        return ""
    width, height = 880, 260
    left, right, top, bottom = 64, 16, 12, 30
    lo = 10 ** math.floor(math.log10(min(values)))
    hi = 10 ** math.ceil(math.log10(max(values)))
    if hi <= lo:
        hi = lo * 10

    def x(i: int) -> float:
        if len(runs) == 1:
            return left + (width - left - right) / 2
        return left + i * (width - left - right) / (len(runs) - 1)

    def y(sec: float) -> float:
        frac = (math.log10(sec) - math.log10(lo)) / (math.log10(hi) - math.log10(lo))
        return top + (1 - frac) * (height - top - bottom)

    parts: list[str] = []
    # horizontal gridlines at every power of ten
    exp = round(math.log10(lo))
    while 10**exp <= hi * 1.0001:
        gy = y(10**exp)
        sec = 10.0**exp
        label = f"{sec:g} s" if sec >= 1 else f"{sec * 1000:g} ms"
        parts.append(
            f'<line x1="{left}" x2="{width - right}" y1="{gy:.1f}" y2="{gy:.1f}" '
            'class="grid"/>'
            f'<text x="{left - 6}" y="{gy + 4:.1f}" class="axis" '
            f'text-anchor="end">{label}</text>'
        )
        exp += 1
    # date labels under the first and last run
    first, last = runs[0]["generated_utc"][:10], runs[-1]["generated_utc"][:10]
    parts.append(
        f'<text x="{x(0):.1f}" y="{height - 8}" class="axis" '
        f'text-anchor="start">{first}</text>'
    )
    if len(runs) > 1:
        parts.append(
            f'<text x="{x(len(runs) - 1):.1f}" y="{height - 8}" class="axis" '
            f'text-anchor="end">{last}</text>'
        )
    legend: list[str] = []
    for k, year_name in enumerate(year_names):
        color = YEAR_COLORS[k % len(YEAR_COLORS)]
        points = [
            (
                x(i),
                y(r["year_totals_sec"][year_name]),
                r,
                r["year_totals_sec"][year_name],
            )
            for i, r in enumerate(runs)
            if r.get("year_totals_sec", {}).get(year_name, 0) > 0
        ]
        if len(points) > 1:
            coords = " ".join(f"{px:.1f},{py:.1f}" for px, py, *_ in points)
            parts.append(
                f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="1.6"/>'
            )
        for px, py, r, sec in points:
            parts.append(
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.6" fill="{color}">'
                f"<title>{year_label(year_name)} &middot; {r['generated_utc']} &middot; "
                f"{fmt_ms(sec * 1000)}</title></circle>"
            )
        legend.append(
            f'<span class="key"><span class="swatch" style="background:{color}"></span>'
            f"{year_label(year_name)}</span>"
        )
    return (
        '<section class="panel"><h2>Total time per year</h2>'
        f'<svg viewBox="0 0 {width} {height}" class="chart" role="img" '
        f'aria-label="Total time per year over {len(runs)} runs">{"".join(parts)}</svg>'
        f'<div class="legend">{"".join(legend)}</div></section>'
    )


def runs_table(runs: list[dict]) -> str:
    if not runs:
        return ""
    rows: list[str] = []
    recent = runs[-RECENT_RUNS:]
    for i in range(len(recent) - 1, -1, -1):
        r = recent[i]
        index = len(runs) - len(recent) + i
        prev = runs[index - 1] if index > 0 else None
        totals = r.get("totals", {})
        # sum of the per-year totals, so the table agrees with the chart
        total_ms = sum(r.get("year_totals_sec", {}).values()) * 1000
        prev_ms = sum(prev.get("year_totals_sec", {}).values()) * 1000 if prev else None
        sha = r.get("commit", "")
        commit = (
            f'<a href="{r["commit_url"]}">{sha[:7]}</a>'
            if r.get("commit_url")
            else sha[:7]
        )
        log = f'<a href="{r["run_url"]}">log</a>' if r.get("run_url") else ""
        rows.append(
            "<tr>"
            f'<td class="day">{r.get("generated_utc", "").replace("T", " ").removesuffix("Z")}</td>'
            f'<td class="mono">{commit}</td>'
            f"<td>{totals.get('verified', 0)}/{totals.get('parts', 0)}</td>"
            f'<td class="time">{fmt_ms(total_ms)}</td>'
            f"{trend_cell(total_ms, prev_ms)}"
            f"<td>{log}</td>"
            "</tr>"
        )
    return (
        f'<section class="panel"><h2>Recent runs ({len(runs)} recorded)</h2>'
        "<table><thead><tr><th>Date (UTC)</th><th>Commit</th><th>Verified</th>"
        "<th>Total</th><th>vs prev</th><th>Run</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table></section>"
    )


CSS = """
  :root { --bg:#0f0f23; --panel:#10101a; --line:#23233a; --txt:#cfd2dc;
          --accent:#ffff66; --green:#44dd77; --warn:#e3b341; --slow:#e5534b; }
  * { box-sizing:border-box; }
  body { font-family:"Segoe UI",system-ui,sans-serif; background:var(--bg);
         color:var(--txt); margin:0; padding:2rem 1.25rem 4rem; }
  .wrap { max-width:920px; margin:0 auto; }
  h1 { color:var(--accent); margin:0 0 .25rem; font-size:1.9rem; }
  p.subtitle { color:#9aa0b4; margin:.2rem 0 1.25rem; max-width:40rem; }
  .chips { display:flex; flex-wrap:wrap; gap:.5rem; margin-bottom:1rem; }
  .chip { background:var(--panel); border:1px solid var(--line); color:#b9c0d4;
          padding:.3rem .7rem; border-radius:999px; font-size:.82rem; }
  .actions { margin:0 0 1.75rem; display:flex; gap:.5rem; flex-wrap:wrap; }
  .btn { display:inline-block; background:#1b2b22; border:1px solid #2f6f4a;
         color:var(--green); padding:.5rem .9rem; border-radius:8px;
         text-decoration:none; font-size:.9rem; }
  .btn:hover { background:#203a2b; }
  h2 { color:var(--green); font-size:1.15rem; border-bottom:1px solid var(--line);
       padding-bottom:.4rem; margin:0 0 .5rem; }
  section.panel { margin:0 0 2rem; }
  details.year { margin:0 0 .75rem; border:1px solid var(--line); border-radius:8px;
                 background:var(--panel); }
  details.year > summary { cursor:pointer; list-style:none; display:flex;
                           justify-content:space-between; align-items:baseline;
                           gap:1rem; padding:.7rem .9rem; }
  details.year > summary::-webkit-details-marker { display:none; }
  details.year > summary::before { content:"\\25B8"; color:var(--green);
                                   margin-right:.5rem; }
  details.year[open] > summary::before { content:"\\25BE"; }
  details.year[open] > summary { border-bottom:1px solid var(--line); }
  .ytitle { color:var(--green); font-weight:600; font-size:1.15rem; margin-right:auto; }
  .ymeta { color:#9aa0b4; font-size:.85rem; font-family:ui-monospace,monospace; }
  details.year table { margin:.25rem 0 .5rem; }
  table { border-collapse:collapse; width:100%; }
  th { text-align:left; color:#8b93ab; font-weight:600; font-size:.78rem;
       text-transform:uppercase; letter-spacing:.04em; padding:.4rem .6rem; }
  td { padding:.35rem .6rem; border-top:1px solid var(--line); font-size:.9rem; }
  td.day { color:#aeb4c8; white-space:nowrap; }
  td.time { font-family:ui-monospace,monospace; color:#fff; text-align:right;
            white-space:nowrap; }
  td.range { font-family:ui-monospace,monospace; color:#7b84a0; font-size:.82rem;
             white-space:nowrap; }
  td.mono { font-family:ui-monospace,monospace; }
  tr:hover td { background:#161627; }
  .barcell { width:30%; }
  .bar { display:block; height:9px; border-radius:5px; background:var(--green);
         min-width:4px; }
  .bar.warn { background:var(--warn); }
  .bar.slow { background:var(--slow); }
  td.status { color:var(--green); text-align:center; }
  tr.s-fail td.status, tr.s-timeout td.status { color:var(--slow); }
  .trend { font-family:ui-monospace,monospace; font-size:.82rem; white-space:nowrap; }
  .trend.faster { color:var(--green); }
  .trend.slower { color:var(--slow); }
  .trend.flat { color:#6f7691; }
  .chart { width:100%; height:auto; display:block; }
  .chart .grid { stroke:var(--line); stroke-width:1; }
  .chart .axis { fill:#7b84a0; font-size:11px; font-family:ui-monospace,monospace; }
  .legend { display:flex; flex-wrap:wrap; gap:.9rem; margin-top:.4rem;
            font-size:.85rem; color:#b9c0d4; }
  .swatch { display:inline-block; width:.8rem; height:.8rem; border-radius:3px;
            margin-right:.35rem; vertical-align:-1px; }
  .note { color:#7b84a0; font-size:.85rem; }
  .slow-list { list-style:none; padding:0; margin:.25rem 0 0; }
  .slow-list li { padding:.3rem 0; border-top:1px solid var(--line);
                  font-size:.9rem; color:#b9c0d4; }
  .slow-list strong { font-family:ui-monospace,monospace; color:#fff; }
  footer { margin-top:2.5rem; color:#6f7691; font-size:.8rem; }
  a { color:var(--green); }
"""


def main() -> None:
    data, runs = load()
    years: dict = data.get("years", {})
    totals: dict = data.get("totals", {})
    prev = previous_run(runs, data.get("generated_utc", ""))

    # Flatten once for global bar scaling and the "slowest" list.
    flat: list[tuple[str, str, str, dict]] = [
        (year_name, day_key, part_key, info)
        for year_name, day_map in years.items()
        for day_key, part_map in day_map.items()
        for part_key, info in part_map.items()
    ]
    max_ms = max((info["median_ms"] for *_, info in flat), default=1.0)
    log_max = math.log10(max_ms + 1) or 1.0

    def bar(ms: float) -> tuple[float, str]:
        # Log scale so sub-millisecond and multi-second bars are both visible.
        pct = max(2.0, math.log10(ms + 1) / log_max * 100)
        cls = "bar slow" if ms >= 5000 else "bar warn" if ms >= 1000 else "bar"
        return pct, cls

    slowest = sorted(flat, key=lambda t: t[3]["median_ms"], reverse=True)[:5]
    slow_items = "".join(
        f"<li><strong>{fmt_ms(info['median_ms'])}</strong> &mdash; "
        f"{year_label(year_name)} Day {day_num(day_key)} "
        f"{part_key.replace('part_', 'Part ')}</li>"
        for year_name, day_key, part_key, info in slowest
    )

    generated = data.get("generated_utc", "")
    runs_per_part = data.get("runs_per_part", "")
    python_ver = data.get("python", "")
    chips = [
        f"{totals.get('parts', 0)} parts",
        f"{totals.get('verified', 0)} verified",
        f"median of {runs_per_part} runs",
        f"~{totals.get('median_sum_sec', 0):.1f}s total",
        f"Python {python_ver}",
        f"{len(runs)} runs recorded" if runs else "no history yet",
    ]
    meta_chips = "".join(f'<span class="chip">{c}</span>' for c in chips)
    buttons = '<a class="btn" href="benchmarks.json">&#8681; benchmarks.json</a>'
    if runs:
        buttons += '<a class="btn" href="history.json">&#8681; history.json</a>'
    trend_note = (
        f'<p class="note">"vs prev" compares with the previous run; changes under '
        f"{TREND_MIN_PCT:.0f}% or {TREND_MIN_MS:.0f} ms are shown as &asymp; "
        "(runner noise).</p>"
        if prev
        else '<p class="note">No previous run recorded yet: trends appear from the '
        "next run.</p>"
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Advent of Code &mdash; Benchmarks</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
  <h1>{STAR} Advent of Code &mdash; Benchmarks</h1>
  <p class="subtitle">Median solution times, measured automatically by GitHub
  Actions. Puzzle inputs are encrypted; answers are verified by hash and never
  shown.</p>
  <div class="chips">{meta_chips}</div>
  <div class="actions">{buttons}</div>
  {history_chart(runs)}
  <section class="panel">
    <h2>Solutions</h2>
    {trend_note}
    {year_sections(years, prev, bar)}
  </section>
  {runs_table(runs)}
  <section class="panel">
    <h2>Slowest solutions</h2>
    <ul class="slow-list">{slow_items}</ul>
  </section>
  <footer>Generated {generated} &middot; median of {runs_per_part} runs/part &middot; Python {python_ver}</footer>
</div>
</body>
</html>
"""
    (DOCS / "index.html").write_text(html)
    print(
        f"Built docs/index.html ({len(years)} years, "
        f"{sum(len(d) for d in years.values())} days, {len(flat)} parts, "
        f"{len(runs)} runs in history)"
    )


if __name__ == "__main__":
    main()
