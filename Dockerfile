# Minimal Dockerfile for Docs2PDF
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    tesseract-ocr-eng \
    default-jdk \
    poppler-utils \
    curl \
    unzip \
    && rm -rf /var/lib/apt/lists/*

# Set Java environment (default-jdk typically installs to /usr/lib/jvm/default-java)
ENV JAVA_HOME=/usr/lib/jvm/default-java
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
COPY web/ ./web/

# Copy PDFix validator jar (must exist in build context)
COPY validate-pdf-*.jar ./

# Create directory for input/output files
RUN mkdir -p /app/input /app/output

# Expose port for web interface
EXPOSE 5000

# Default command (can be overridden)
CMD ["python", "-c", "from docs2pdf import convert_to_accessible_pdf; print('Docs2PDF is ready! Use: docker-compose run --rm docs2pdf <command>')"]
