# AGENTS.md

## Cursor Cloud specific instructions

### Overview

Docs2PDF is a Python 3.12 document-to-accessible-PDF converter with a Flask web UI. It uses OpenAI GPT-4o for AI analysis and PDFix for validation. See `All_readme/README.md` for full documentation.

### System dependencies (pre-installed on VM)

- **tesseract-ocr** + **tesseract-ocr-eng**: required by `pytesseract` for OCR
- **poppler-utils**: required by `pdf2image` for PDF-to-image conversion
- **Java 21 (OpenJDK)**: required by the PDFix validator JAR (`validate-pdf-0.6.3.jar` in project root)

### Running the app

- **Package manager**: `uv` (lockfile: `uv.lock`). Run `uv sync` from project root to install Python deps into `.venv/`.
- **Flask web server**: `.venv/bin/python app.py` (default port 5000). Set `FLASK_DEBUG=true` for hot reload.
- **Python library**: `from docs2pdf import convert_to_accessible_pdf` — see `example_usage.py` and `All_readme/README.md`.

### Environment variables

- `OPENAI_API_KEY` (required for AI features) — must be set in `.env` or as an env var. Without it, the app starts but AI analysis returns 401 errors.
- Copy `.env.example` to `.env` if `.env` doesn't exist: `cp .env.example .env`

### Testing

- No pytest suite exists. Use `python test_installation.py` for a smoke test verifying imports, system deps, and env vars.
- The Flask app can be tested via `curl http://localhost:5000/` (HTTP 200) and file upload via the `/upload` endpoint.

### Gotchas

- `uv` is installed via `pip install uv` into `~/.local/bin`. Ensure `PATH` includes `$HOME/.local/bin`.
- The `.venv` is created by `uv sync` in the project root. Always use `.venv/bin/python` to run scripts, or activate with `source .venv/bin/activate`.
- No linter/formatter is configured in `pyproject.toml`. Use `ruff` or `flake8` ad-hoc if needed.
