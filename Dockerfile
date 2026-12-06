
FROM python:3.14-slim-bookworm

# Python configuration
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

WORKDIR /app

# Install required system libraries
RUN apt-get update && apt-get install -y --no-install-recommends \
    libatomic1 \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Install Chromium and its Linux dependencies
RUN playwright install --with-deps chromium

# Copy project files
COPY . .

# Create database directory
RUN mkdir -p /data

# Collect Django static files
RUN python manage.py collectstatic --noinput

# Expose application port
EXPOSE 8000

# Start Django application
CMD ["sh", "-c", "python manage.py collectstatic --noinput && python manage.py migrate --noinput && gunicorn app.wsgi:application --bind 0.0.0.0:8001 --workers 2 --timeout 300"]
