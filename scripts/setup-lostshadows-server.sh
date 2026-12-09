#!/usr/bin/env bash
# Run once ON clhq-server-1 as root (sudo). Does not touch Tailscale configuration.
set -euo pipefail
umask 077
[[ "$(id -u)" == 0 && "$(hostname -s)" == clhq-server-1 ]] || { echo "Run with sudo on clhq-server-1"; exit 1; }
id stylelabagent >/dev/null
command -v docker >/dev/null
command -v tailscale >/dev/null
command -v python3 >/dev/null
ROOT=/srv/lostshadows
if [[ -e "$ROOT" || -L "$ROOT" ]]; then
    echo "$ROOT already exists. Refusing to modify existing setup; inspect it first."
    exit 1
fi
if ss -H -ltn 'sport = :18767 or sport = :8444' | grep -q .; then
    echo "Proposed port 18767 or 8444 is already in use. Stop and inspect; no changes made."
    exit 1
fi
HOST="$(tailscale status --json | python3 -c 'import json,sys; print(json.load(sys.stdin)["Self"]["DNSName"].rstrip("."))')"
[[ "$HOST" == *.ts.net && "$HOST" =~ ^[a-zA-Z0-9.-]+$ ]] || { echo "Cannot determine Tailscale DNS name"; exit 1; }
install -d -m 0700 -o stylelabagent -g "$(id -gn stylelabagent)" "$ROOT" "$ROOT/releases" "$ROOT/shared" "$ROOT/incoming"
install -d -m 0700 -o 10001 -g 10001 "$ROOT/shared/data" "$ROOT/backups"
install -d -m 0755 -o stylelabagent -g "$(id -gn stylelabagent)" "$ROOT/shared/music" "$ROOT/shared/music/generated"
python3 - "$ROOT/shared/runtime.env" "$HOST" <<'PYSETUP'
import os, secrets, sys
p, host = sys.argv[1:]
with open(p, "x") as f:
    f.write("DJANGO_SECRET_KEY=" + secrets.token_hex(48) + "\n")
    f.write("LOSTSHADOWS_HOST=" + host + "\nLOSTSHADOWS_HTTPS_PORT=8444\n")
os.chmod(p, 0o600)
PYSETUP
chown stylelabagent:"$(id -gn stylelabagent)" "$ROOT/shared/runtime.env"
echo "Setup complete. Proposed private URL: https://$HOST:8444/"
echo "Next: copy your generated music; run pipeline preflight, then deploy; configure Serve separately."
