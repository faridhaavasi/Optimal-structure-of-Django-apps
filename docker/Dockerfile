FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY docker/docker-entrypoint.sh /usr/local/bin/docker-entrypoint.dev
COPY docker/docker-entrypoint.prod.sh /usr/local/bin/docker-entrypoint.prod
RUN sed -i 's/\r$//' /usr/local/bin/docker-entrypoint.dev /usr/local/bin/docker-entrypoint.prod

COPY app/ .
COPY pytest.ini /pytest.ini

ENTRYPOINT ["/bin/sh", "/usr/local/bin/docker-entrypoint.prod"]
CMD ["gunicorn", "core.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "4", "--threads", "2", "--timeout", "60", "--access-logfile", "-", "--error-logfile", "-"]
