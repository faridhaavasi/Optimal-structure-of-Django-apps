# Django Project Template

This template has separate Docker Compose files for development, staging, and production. Run the commands from the repository root with Docker Engine in Linux container mode and Docker Compose V2.

| Environment | Compose file | Environment file | Web service | PostgreSQL and Redis |
| --- | --- | --- | --- | --- |
| Development | `docker/docker-compose.yml` | `.env.dev` | `127.0.0.1:8000`, Django with auto-reload | Compose services with local ports |
| Staging | `docker/docker-compose.stage.yml` | `.env.stage` | `127.0.0.1:8001`, Gunicorn | Compose services on the private project network |
| Production | `docker/docker-compose.prod.yml` | `.env.prod` | `127.0.0.1:9191`, Gunicorn behind a reverse proxy | External services |

## Development

Create `.env.dev` from `.env.dev.example`. The example values work for local development.

```sh
cp .env.dev.example .env.dev
docker compose --env-file .env.dev -f docker/docker-compose.yml up --build -d --wait
docker compose --env-file .env.dev -f docker/docker-compose.yml exec web python manage.py createsuperuser
docker compose --env-file .env.dev -f docker/docker-compose.yml exec web python -m pytest -c /pytest.ini
```

Open the admin at `http://localhost:8000/admin/` or Swagger at `http://localhost:8000/api/docs/`. Compose mounts `app/` from the host, so Django reloads after source changes. Set `WEB_PORT`, `POSTGRES_PORT`, or `REDIS_PORT` in `.env.dev` to change the published ports.

## Staging

Copy `.env.stage.example` to `.env.stage` and set a staging-specific `SECRET_KEY` and `POSTGRES_PASSWORD`. If staging has a domain, add it to `ALLOWED_HOSTS`.

```sh
docker compose --env-file .env.stage -f docker/docker-compose.stage.yml config --quiet
docker compose --env-file .env.stage -f docker/docker-compose.stage.yml up --build -d --wait
docker compose --env-file .env.stage -f docker/docker-compose.stage.yml exec web python manage.py check
```

The admin is available at `http://localhost:8001/admin/`. To run staging over HTTPS, apply the reverse proxy settings in the production section and set `DJANGO_HTTPS=True`.

## Production

Copy `.env.prod.example` to `.env.prod` and configure the following values.

| Variable | Value |
| --- | --- |
| `SECRET_KEY` | A production-specific Django secret key |
| `ALLOWED_HOSTS` | Comma-separated domain names without URL schemes |
| `DATABASE_URL` | PostgreSQL URL, for example `postgresql://user:password@postgres:5432/django` |
| `REDIS_URL` | Redis URL, for example `redis://redis:6379/0` |
| `PROD_NETWORK` | Existing Docker network name. Defaults to `devopsio`. |
| `CSRF_TRUSTED_ORIGINS` | Optional comma-separated trusted origins with URL schemes |

URL-encode any reserved characters in credentials embedded in a URL. PostgreSQL and Redis must be reachable from the web container. To create the default network, run `docker network create devopsio`. If the dependencies run in Docker, attach them to the network selected by `PROD_NETWORK`.

```sh
docker compose --env-file .env.prod -f docker/docker-compose.prod.yml config --quiet
docker compose --env-file .env.prod -f docker/docker-compose.prod.yml up --build -d --wait
docker compose --env-file .env.prod -f docker/docker-compose.prod.yml exec web python manage.py check --deploy
```

Production redirects HTTP to HTTPS by default. Configure the reverse proxy to terminate TLS, preserve `Host`, and set `X-Forwarded-Proto` based on the incoming connection. A proxy on the host can use `127.0.0.1:9191`. A proxy on the shared Docker network can use `web:8000`.

Staging and production run the code packaged in the image. The web container applies migrations and runs `collectstatic` before starting Gunicorn. WhiteNoise serves static files. By default, uploads are stored in the media volume. To serve uploads, configure media routing in the reverse proxy or set `USE_S3=True` and `AWS_STORAGE_BUCKET_NAME` to use S3. For an S3-compatible service, set `AWS_S3_ENDPOINT_URL` as needed.

## Common operations

```sh
docker compose --env-file .env.dev -f docker/docker-compose.yml logs -f web
docker compose --env-file .env.dev -f docker/docker-compose.yml down
```

For staging or production, use the matching Compose and environment files. `down` preserves named volumes. Each environment has its own Compose project name. If you have an existing database volume, check its project name before switching. Pass the original name with `-p` to keep using that project.

The Bash helper supports `up` and `down` for all three environments.

```sh
bash start.sh --profile dev --network local --action up
bash start.sh --profile stage --network local --action up
bash start.sh --profile prod --network local --action down
```

The `--network` option controls the web port's bind address. Use `local` for loopback, `full` for all interfaces, or `netbird` for the NetBird IP. Use a host name or IP address listed in `ALLOWED_HOSTS` when opening the app.
