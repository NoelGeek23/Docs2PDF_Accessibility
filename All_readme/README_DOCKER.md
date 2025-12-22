# Docker Setup for Docs2PDF

## Quick Start

### 1. Set up environment variables

Copy the example environment file and add your API key:

```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### 2. Build the Docker image

```bash
docker build -t docs2pdf .
```

### 3. Run with Docker Compose (recommended)

```bash
docker-compose up
```

Or run a single command:

```bash
docker-compose run --rm docs2pdf python -c "from docs2pdf import convert_to_accessible_pdf; print('Ready!')"
```

### 4. Run the web interface

Start the web server:

```bash
docker-compose run --rm -p 5000:5000 docs2pdf python app.py
```

Or modify `docker-compose.yml` to set the default command, then use:

```bash
docker-compose up
```

Access the web interface at `http://localhost:5000`.

### 5. Process documents

Place your input files in the `input/` directory and access output from `output/`:

```bash
# Create directories
mkdir -p input output

# Copy your document
cp your_document.pdf input/

# Run conversion
docker-compose run --rm docs2pdf python -c "
from docs2pdf import convert_to_accessible_pdf
convert_to_accessible_pdf(
    'input/your_document.pdf',
    'output/accessible.pdf',
    run_pac=True
)
"

# Access the result
ls output/
```

### 6. Process documents via command line

Alternatively, you can process documents directly via command line:

```bash
# Build
docker build -t docs2pdf .

# Run with environment variables
docker run --rm \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output \
  -e OPENAI_API_KEY=your-key-here \
  docs2pdf python -c "from docs2pdf import convert_to_accessible_pdf; convert_to_accessible_pdf('input/doc.pdf', 'output/out.pdf')"

# Interactive shell
docker run -it --rm \
  -v $(pwd):/app/workspace \
  -e OPENAI_API_KEY=your-key-here \
  docs2pdf bash
```

## Environment Variables

The Docker container supports these environment variables:

- `OPENAI_API_KEY` (required) - Your OpenAI API key
- `TESSERACT_CMD` (optional) - Path to Tesseract (default: `/usr/bin/tesseract` in container)
- `PDFIX_VALIDATOR_JAR_PATH` (optional) - Path to PDFix validator jar
- `LOG_LEVEL` (optional) - Logging level (default: INFO)

These can be set in:
1. `.env` file (mounted into container)
2. `docker-compose.yml` environment section
3. Docker `-e` flags
4. Environment variables in your shell

## Volume Mounts

- `./input:/app/input:ro` - Input documents (read-only)
- `./output:/app/output` - Output accessible PDFs (read-write)
- `./.env:/app/.env:ro` - Environment variables (read-only)

## Notes

- The Docker image includes Tesseract OCR and Java runtime
- The PDFix validator jar is copied into the image during build
- All dependencies are pre-installed for faster startup
- Use volumes to persist input/output files on your host machine

