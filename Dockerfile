# Use standard lightweight python base image
FROM python:3.12-slim

# Prevent python from writing pyc files and buffering stdout
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install system dependencies including optional tesseract for OCR support
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    tesseract-ocr \
    && rm -rf /var/lib/apt/lists/*

# Copy and install python dependencies
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy all project source code files
COPY . /app/

# Expose flask port
EXPOSE 5000

# Run using gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
