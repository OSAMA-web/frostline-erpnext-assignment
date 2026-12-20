#!/bin/bash
# usage: erpnext-setup/run.sh <script.py> [lines]
# Copies a script into the frappe_docker backend container and runs it with a fresh globals dict.
# Set FRAPPE_DOCKER to your frappe_docker checkout (default: ~/Projects/frappe_docker).
set -e
src="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
cd "${FRAPPE_DOCKER:-$HOME/Projects/frappe_docker}"
n=$(basename "$src")
docker compose -f pwd.yml cp "$src" backend:/tmp/$n >/dev/null
docker compose -f pwd.yml exec -T backend bench --site frontend execute "exec(open('/tmp/$n').read(), {'__name__': 'script'})" 2>&1 | tail -${2:-60}
