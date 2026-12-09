# UTF-8 BOM requirements includes

Requirements include discovery accepts a leading UTF-8 byte order mark before
`-r` / `--requirement` directives, including in nested files and CRLF files.
The shared directive parser removes that leading marker before recognizing pip
include syntax; containment, cycle/depth and inspection budgets are unchanged.

## Release history

The fix ([#648](https://github.com/yeongseon/azure-functions-doctor-python/issues/648))
first shipped in **v0.23.2** (GitHub release, 2026-11-23). As of December 9, 2026
PyPI's latest is **0.23.1**, which does not contain it.

Verified with a `requirements.txt` that starts with a BOM and contains
`-r base.txt`, where `base.txt` declares `azure-functions`:

| Version | Result |
| --- | --- |
| 0.23.1 (PyPI) | `azure-functions package` fails; summary `1 fail`, exit `1` |
| 0.23.2 (source) | All required checks pass; exit `0` |

## If you are on 0.23.1

Either upgrade once 0.23.2 or later is published to PyPI, or save
`requirements.txt` without the leading BOM (for example, "UTF-8" rather than
"UTF-8 with BOM" in your editor). Table, JSON and SARIF reported the same
result before the fix.
