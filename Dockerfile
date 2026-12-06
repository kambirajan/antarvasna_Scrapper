
FROM python:3.14-slim-bookworm

# Python settings
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Install Chromium and required Linux dependencies
RUN playwright install --with-deps chromium

# Copy Django project
COPY . .

# Create persistent database directory
RUN mkdir -p /data

# Collect static files
RUN python manage.py collectstatic --noinput

# Expose Django application port
EXPOSE 8000

# Start Django using Gunicorn
CMD ["sh", "-c", "python manage.py collectstatic --noinput && python manage.py migrate --noinput && gunicorn app.wsgi:application --bind 0.0.0.0:8000 --workers 2 --timeout 300"]
