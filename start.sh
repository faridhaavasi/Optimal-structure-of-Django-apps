#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

usage() {
    echo "Usage: bash start.sh [--profile dev|stage|prod] [--network local|full|netbird] [--action up|down]" >&2
    exit 2
}

profile=dev
network=local
action=up

while [[ $# -gt 0 ]]; do
    [[ $# -ge 2 ]] || usage
    case "$1" in
        --profile) profile="$2" ;;
        --network) network="$2" ;;
        --action) action="$2" ;;
        *) usage ;;
    esac
    shift 2
done

compose=(docker compose)
case "$profile" in
    dev)
        compose+=(--env-file .env.dev -f docker/docker-compose.yml)
        ;;
    stage)
        compose+=(--env-file .env.stage -f docker/docker-compose.stage.yml)
        ;;
    prod)
        compose+=(--env-file .env.prod -f docker/docker-compose.prod.yml)
        ;;
    *) usage ;;
esac

case "$network" in
    local) export HOST_IP=127.0.0.1 ;;
    full) export HOST_IP=0.0.0.0 ;;
    netbird)
        HOST_IP=$(netbird status --ipv4 | awk 'NR == 1 {print $1}')
        [[ -n "$HOST_IP" ]] || { echo "NetBird did not return an IPv4 address." >&2; exit 1; }
        export HOST_IP
        ;;
    *) usage ;;
esac

case "$action" in
    up) exec "${compose[@]}" up --build -d --wait ;;
    down) exec "${compose[@]}" down ;;
    *) usage ;;
esac
