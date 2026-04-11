#!/usr/bin/env bash
set -euo pipefail

: "${IMAGE_TAG:=latest}"

export IMAGE_TAG

docker compose pull
docker compose up -d --remove-orphans

docker image prune -f
