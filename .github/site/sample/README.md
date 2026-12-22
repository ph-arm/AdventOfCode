Made-up benchmark data (no real timings, no answers) used by the `lint.yml` CI
check to build the site from `.github/site/index.html.j2`, so template and
builder errors are caught on pull requests. It covers both years expanded and
collapsed, faster/slower/flat trends, a failed and a timed-out part, and the
run history.

```bash
python .github/scripts/build_site.py --data .github/site/sample --out /tmp/site
```
