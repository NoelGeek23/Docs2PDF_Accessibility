# Minimal Dockerfile for Docs2PDF
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-eng \
    openjdk-17-jdk \
    curl \
    unzip \
    && rm -rf /var/lib/apt/lists/*

# Set Java environment
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PATH="${JAVA_HOME}/bin:${PATH}"

# Set default environment variables
ENV PYTHONUNBUFFERED=1
ENV TESSERACT_CMD=/usr/bin/tesseract

# Copy requirements first for better Docker layer caching
COPY pyproject.toml ./

# Install Python dependencies
RUN pip install --no-cache-dir -e .

# Copy application code
COPY docs2pdf/ ./docs2pdf/
COPY *.py ./

# Copy PDFix validator jar (must exist in build context)
COPY validate-pdf-*.jar ./

# Create directory for input/output files
RUN mkdir -p /app/input /app/output

# Default command (can be overridden)
CMD ["python", "-c", "from docs2pdf import convert_to_accessible_pdf; print('Docs2PDF is ready! Use: docker-compose run --rm docs2pdf <command>')"]
