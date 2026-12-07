#!/usr/bin/env bash
set -euo pipefail
umask 077
ZIP="$(realpath "${1:?Usage: bash installer ZIP [--prepare-only]}")"
MODE="${2:-}"
cd "$(git rev-parse --show-toplevel)"
[[ -f new_hero_classes.py && -f make_excel_files.py ]] || { echo 'Run inside the existing Lost_Shadows repository.' >&2; exit 1; }
[[ "$(git branch --show-current)" != main && -n "$(git branch --show-current)" ]] || { echo 'Switch to a development branch first; main is protected.' >&2; exit 1; }
export ZIP
python3 - <<'PY'
import os, pathlib, shutil, tempfile, zipfile, stat
root=pathlib.Path.cwd().resolve()
with zipfile.ZipFile(os.environ['ZIP']) as z:
    if z.testzip() is not None: raise SystemExit('Corrupt release archive')
    files=[]
    for i in z.infolist():
        p=pathlib.PurePosixPath(i.filename)
        if p.is_absolute() or '..' in p.parts or '\\' in i.filename or stat.S_ISLNK(i.external_attr>>16): raise SystemExit('Unsafe archive entry')
        if i.is_dir(): continue
        dest=root.joinpath(*p.parts)
        if not dest.resolve().is_relative_to(root) or dest.is_symlink(): raise SystemExit(f'Unsafe destination {p}')
        if dest.exists() and (not dest.is_file() or dest.read_bytes()!=z.read(i)):
            raise SystemExit(f'Existing file differs: {p}. Nothing installed. Preserve your edits before retrying.')
        files.append((i,dest))
    for i,dest in files:
        if dest.exists(): continue
        dest.parent.mkdir(parents=True,exist_ok=True)
        with z.open(i) as src, dest.open('xb') as out: shutil.copyfileobj(src,out)
        if dest.is_relative_to(root/'private_assets'): dest.chmod(0o600)
    print(f'PASS: {len(files)} release files verified/installed; legacy files untouched.')
PY
# Confirm both private audio and SQLite will be ignored, even on an unusual git setup.
for p in private_assets/music/battle/battle_one.mp3 db.sqlite3 .venv/; do
  git check-ignore -q "$p" || { echo "STOP: $p is not ignored" >&2; exit 1; }
done
[[ "$MODE" != --prepare-only ]] || exit 0
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.in
python -m pip check
if [[ -f db.sqlite3 ]]; then
  mkdir -p .local_backups
  python - <<'PY'
import sqlite3,datetime,pathlib
src=sqlite3.connect('file:db.sqlite3?mode=ro',uri=True)
p=pathlib.Path('.local_backups')/('db-before-v2.0-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.sqlite3')
with sqlite3.connect(p) as dst: src.backup(dst)
src.close(); p.chmod(0o600); print('Existing database backed up:',p)
PY
fi
python manage.py migrate --noinput
chmod 600 db.sqlite3
python manage.py seed_game
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test game engine
python manage.py collectstatic --noinput
printf '\nPASS: installation and local checks complete. Open http://localhost:8008/\n'
exec python manage.py runserver 127.0.0.1:8008
