# mlhw-

## Cursor Cloud specific instructions

### Repository shape (non-obvious)

- The base branch (`master`) is intentionally near-empty: it contains only this file
  and a placeholder `README.md`. There is **no application, dependency manifest, or
  test suite on `master`**, so there is nothing to build/run there beyond the system
  toolchain.
- Actual work lives on separate feature branches, each a small **standalone Python
  script** with its own `requirements.txt` when it needs third-party packages
  (e.g. `btc_monitor.py` with `requests`/`feedparser`, `build_radnet_xlsx.py` for
  xlsx generation). Check out the relevant branch to work on a given project.

### Toolchain

- Python 3.12 and Node 22 are preinstalled. These projects are Python-based.
- System Python is PEP 668 externally-managed. Install packages with a user install:
  `python3 -m pip install --break-system-packages -r requirements.txt`
  (or create a venv: `python3 -m venv .venv && . .venv/bin/activate`).

### Running / lint / test

- No lint or test framework is configured in this repo. Scripts are run directly,
  e.g. `python3 <script>.py`. Read the branch's `README.md` for per-script usage,
  since each project documents its own entry point and any network requirements.
