#!/usr/bin/env bash
# Sourced by scenario scripts. Never reuse existing namespaces.
set -euo pipefail
[[ $EUID == 0 ]] || { echo 'Run with sudo bash' >&2; exit 1; }
cd -- "$(dirname -- "$0")"
for n in nl-c nl-r nl-s; do
    if [[ -e /var/run/netns/$n ]]; then
        echo "$n already exists. Choose a clean lab." >&2
        exit 1
    fi
done
bash ./up.sh
trap 'echo "Setup interrupted. Inspect lab nodes before cleanup." >&2' ERR
