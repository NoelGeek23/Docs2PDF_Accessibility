# Environment Setup Guide

## Files Created

1. **`.env.example`** - Template showing required environment variables
2. **`.env`** - Your actual environment file (not committed to git)
3. **`Dockerfile`** - Minimal Docker image configuration
4. **`docker-compose.yml`** - Docker Compose configuration
5. **`.dockerignore`** - Files to exclude from Docker build
6. **`docs2pdf/env_config.py`** - Environment variable loader module

## Quick Setup

### 1. Configure Environment Variables

Edit the `.env` file and add your OpenAI API key:

```bash
OPENAI_API_KEY=sk-your-actual-api-key-here
```

The library will automatically load this when imported.

### 2. Using Docker

**Build the image:**
```bash
docker build -t docs2pdf .
```

**Run with Docker Compose:**
```bash
docker-compose up
```

**Or run a single command:**
```bash
docker-compose run --rm docs2pdf python -c "from docs2pdf import convert_to_accessible_pdf; print('Ready!')"
```

## Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | Yes | None | Your OpenAI API key for AI features |
| `TESSERACT_CMD` | No | Auto-detected | Path to Tesseract OCR executable |
| `PDFIX_VALIDATOR_JAR_PATH` | No | Auto-detected | Path to PDFix validator jar file |
| `LOG_LEVEL` | No | INFO | Logging level (DEBUG, INFO, WARNING, ERROR) |

## How It Works

1. When you import `docs2pdf`, it automatically loads environment variables
2. First, it tries to load from `.env` file (if `python-dotenv` is installed)
3. Then, it falls back to system environment variables
4. Finally, you can pass values directly to functions

Priority order:
1. Function parameter (highest priority)
2. `.env` file
3. System environment variable
4. Auto-detection/defaults (lowest priority)

## Docker Environment

The Docker container:
- Includes all system dependencies (Tesseract, Java)
- Loads environment variables from `.env` file
- Mounts `input/` and `output/` directories
- Includes the PDFix validator jar

## Security Notes

- **Never commit `.env` file to git** - It's in `.gitignore`
- Use `.env.example` as a template for documentation
- In production, use secure secret management
- For Docker, consider using Docker secrets or environment variable injection

