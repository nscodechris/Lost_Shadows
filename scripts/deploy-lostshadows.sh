#!/usr/bin/env bash
# Runs only on the dedicated home-server agent. No other Compose project is touched.
set -Eeuo pipefail
umask 077
unset LOSTSHADOWS_IMAGE
ACTION="${1:?preflight, deploy or rollback}"
APPROVAL="${2:-NOT-APPROVED}"
BUILD="${3:?Azure build ID}"
[[ "$BUILD" =~ ^[0-9]+$ ]] || { echo "Invalid build ID"; exit 1; }
[[ "$(hostname -s)" == clhq-server-1 ]] || { echo "Wrong deployment host"; exit 1; }
case "$ACTION:$APPROVAL" in
  preflight:NOT-APPROVED|deploy:DEPLOY-LOSTSHADOWS|rollback:ROLLBACK-LOSTSHADOWS) ;;
  *) echo "Invalid action/approval pair"; exit 1;;
esac
ROOT=/srv/lostshadows
SOURCE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$SOURCE"
# Reuse existing home-server Docker permissions.
if ! docker info >/dev/null 2>&1; then
    if ! sudo -n /usr/bin/docker info >/dev/null 2>&1; then
        echo "Docker unavailable to the deployment agent."
        exit 1
    fi
    docker() { sudo -n /usr/bin/docker "$@"; }
fi
docker compose version
[[ -d "$ROOT/releases" && -f "$ROOT/shared/runtime.env" && -d "$ROOT/shared/data" && -d "$ROOT/shared/music" && -d "$ROOT/backups" ]] || {
    echo "Run the one-time server setup first."; exit 1; }
exec 9>"$ROOT/deploy.lock"
flock -n 9 || { echo "Another Lost Shadows operation is active"; exit 1; }

compose() {
  local release="$1"; shift
  docker compose -p lostshadows --env-file "$release/release.env" -f "$release/compose.yaml" "$@"
}
release_path() {
  local link="$1"
  [[ -L "$ROOT/$link" ]] || return 1
  local target
  target="$(readlink -f "$ROOT/$link")"
  [[ "$target" == "$ROOT/releases/"* && -f "$target/release.env" && -f "$target/compose.yaml" ]] || return 1
  printf '%s\n' "$target"
}
set_link() {
  local link="$1" target="$2"
  ln -sfn "$target" "$ROOT/.$link.tmp"
  mv -Tf "$ROOT/.$link.tmp" "$ROOT/$link"
}
health() {
  local release="$1"
  for _ in $(seq 1 40); do
    if curl --silent --fail --max-time 4 http://127.0.0.1:18767/healthz/ | grep -q '"status": "ok"'; then
      curl --silent --fail --max-time 8 -H 'X-Forwarded-Proto: https' http://127.0.0.1:18767/static/game/style.css >/dev/null && return 0
    fi
    sleep 2
  done
  compose "$release" logs --tail 60 web || true
  return 1
}
backup_db() {
  local release="$1" name="$2"
  compose "$release" run --rm --no-deps -T --volume "$ROOT/backups:/backups" web     python scripts/deploy-db.py backup "$name"
}
restore_db() {
  local release="$1" name="$2"
  compose "$release" run --rm --no-deps -T --volume "$ROOT/backups:/backups:ro" web     python scripts/deploy-db.py restore "$name"
}
old="$(release_path current || true)"
if [[ -L "$ROOT/current" && -z "$old" ]]; then echo "Invalid current release link"; exit 1; fi

if [[ "$ACTION" == rollback ]]; then
  previous="$(release_path previous || true)"
  [[ -n "$old" && -n "$previous" && "$old" != "$previous" ]] || { echo "No previous release"; exit 1; }
  compose "$previous" config --quiet
  compose "$old" stop web
  if ! backup_db "$old" "rollback-$BUILD"; then
    compose "$old" up -d --no-build web; exit 1
  fi
  # Refuse downgrade if the previous image cannot understand the live DB schema.
  if ! compose "$previous" run --rm --no-deps -T web python scripts/deploy-db.py compatible; then
    echo "Rollback refused: schema is not compatible. Restarting current release."
    compose "$old" up -d --no-build web
    exit 1
  fi
  set_link previous "$old"
  set_link current "$previous"
  if ! compose "$previous" up -d --no-build --force-recreate web || ! health "$previous"; then
    echo "Rollback candidate failed. Live DB retained. Inspect logs."
    compose "$previous" stop web || true
    exit 1
  fi
  echo "ROLLBACK PASS: existing saved adventures retained."
  exit 0
fi

python3 scripts/check-deploy-assets.py
image="lostshadows-web:build-$BUILD"
# Existing running images are not overwritten. Azure Build IDs are unique.
if docker image inspect "$image" >/dev/null 2>&1; then
  echo "Build image already exists; use a new pipeline run ID."; exit 1
fi
docker build --label "org.opencontainers.image.revision=$(git rev-parse HEAD)" -t "$image" .
docker run --rm --network none "$image" python manage.py check
docker run --rm --network none \
  -v "$ROOT/shared/music:/app/private_assets/music:ro" \
  "$image" python manage.py test game engine --verbosity 1
docker run --rm --network none -v "$SOURCE:/src:ro" -w /src node:22-bookworm-slim node scripts/test_presentation.js
docker run --rm --network none -v "$SOURCE:/src:ro" -w /src node:22-bookworm-slim node scripts/test_audio402.js
# Exercise real production settings on a disposable container database.
docker run --rm --network none --env-file "$ROOT/shared/runtime.env" \
  -e DJANGO_SETTINGS_MODULE=lost_shadows.production -e LOSTSHADOWS_DB=/tmp/preflight.sqlite3 \
  "$image" sh -ec 'python manage.py check --deploy --fail-level ERROR; python manage.py migrate --noinput; python manage.py seed_game; python manage.py test scripts.test_deploy_lostshadows --verbosity 1'
# Require all 31 private tracks to be installed; test read permissions from inside the image.
docker run --rm --network none -v "$ROOT/shared/music:/app/private_assets/music:ro" \
  "$image" python -c 'from game.soundtrack import GENERATED_IDS,generated_path; from pathlib import Path; missing=[k for k in sorted(GENERATED_IDS) if not generated_path(Path("/app"),k) or generated_path(Path("/app"),k).stat().st_size<1024]; assert not missing, missing; [generated_path(Path("/app"),k).open("rb").close() for k in GENERATED_IDS]; print("PASS: all 31 private tracks readable")'

if [[ -z "$old" ]]; then
  if ss -H -ltn 'sport = :18767' | grep -q .; then
    echo "Port 18767 is already in use; no deployment attempted."; exit 1
  fi
  if [[ -n "$(docker ps -aq --filter label=com.docker.compose.project=lostshadows)" ]]; then
    echo "Unmanaged Lost Shadows containers exist; inspect before proceeding."; exit 1
  fi
fi
if [[ "$ACTION" == preflight ]]; then
  echo "PREFLIGHT PASS: production service, database, Tailscale and other projects unchanged."
  exit 0
fi

release="$ROOT/releases/$BUILD"
mkdir "$release"
cp compose.lostshadows.yaml "$release/compose.yaml"
printf 'LOSTSHADOWS_IMAGE=%s\n' "$image" > "$release/release.env"
compose "$release" config --quiet
if [[ -n "$old" ]]; then compose "$old" stop web; fi
# Stop writes first; back up using SQLite's backup API (includes WAL content).
if ! backup_db "$release" "before-$BUILD"; then
  if [[ -n "$old" ]]; then compose "$old" up -d --no-build web; fi
  echo "Backup failed; no migration attempted."; exit 1
fi
if ! compose "$release" run --rm --no-deps -T web sh -ec 'python manage.py migrate --noinput; python manage.py seed_game'; then
  echo "Migration failed before candidate exposure. Restoring stopped-data backup."
  restore_db "$release" "before-$BUILD"
  if [[ -n "$old" ]]; then compose "$old" up -d --no-build web; fi
  exit 1
fi
if [[ -n "$old" ]]; then set_link previous "$old"; fi
set_link current "$release"
# After candidate starts it may accept writes: never silently restore an older DB.
if ! compose "$release" up -d --no-build --force-recreate web || ! health "$release"; then
  compose "$release" stop web || true
  echo "Candidate failed after possible exposure. Data preserved; use guarded rollback or inspect."
  exit 1
fi
echo "DEPLOY PASS: Lost Shadows available on 127.0.0.1:18767."
