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
import datetime, hashlib, json, os, pathlib, shutil, sqlite3, stat, tempfile, zipfile
root=pathlib.Path.cwd().resolve()
sha=lambda data:hashlib.sha256(data).hexdigest()
manifest_name='scripts/release-v2.9-manifest.json'
with zipfile.ZipFile(os.environ['ZIP']) as z:
    if z.testzip() is not None: raise SystemExit('Corrupt release archive')
    manifest=json.loads(z.read(manifest_name))
    entries=[i for i in z.infolist() if not i.is_dir()]
    if len({i.filename for i in entries})!=len(entries): raise SystemExit('Duplicate archive entry')
    if {i.filename for i in entries}!={*manifest['files'],manifest_name}: raise SystemExit('Unexpected release file set')
    changes=[]
    for i in entries:
        p=pathlib.PurePosixPath(i.filename)
        if p.is_absolute() or '..' in p.parts or '\\' in i.filename or stat.S_ISLNK(i.external_attr>>16): raise SystemExit('Unsafe archive entry')
        dest=root.joinpath(*p.parts)
        if not dest.resolve().is_relative_to(root) or any(x.is_symlink() for x in [dest,*dest.parents] if x.is_relative_to(root)): raise SystemExit(f'Unsafe destination {p}')
        payload=z.read(i); digest=sha(payload)
        info=manifest['files'].get(i.filename,{})
        if i.filename!=manifest_name and digest!=info['sha256']: raise SystemExit(f'Hash mismatch: {p}')
        if dest.exists():
            if not dest.is_file(): raise SystemExit(f'Not a regular file: {p}')
            old=sha(dest.read_bytes())
            if old==digest: continue
            if old not in (info.get('v2.0.0'),info.get('v2.1.0'),info.get('v2.2.0'),info.get('v2.7.0'),info.get('v2.7.1'),info.get('v2.8.0'),info.get('v2.8.1'),info.get('v2.8.1_raw')): raise SystemExit(f'Local file differs: {p}. Nothing installed. Preserve edits before retrying.')
        changes.append((i,dest))
    # No release payload touches runtime state, user accounts or legacy sources.
    backup=root/'.local_backups'/('before-v2.9-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    if changes:
        backup.mkdir(parents=True,mode=0o700)
        db=root/'db.sqlite3'
        if db.exists():
            with sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True) as src, sqlite3.connect(backup/'db.sqlite3') as dst:
                src.backup(dst)
                if dst.execute('PRAGMA integrity_check').fetchone()[0]!='ok': raise SystemExit('Database backup integrity failed. Nothing installed.')
            (backup/'db.sqlite3').chmod(0o600)
        for i,dest in changes:
            if dest.exists():
                target=backup/'source'/dest.relative_to(root); target.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(dest,target)
        for i,dest in changes:
            dest.parent.mkdir(parents=True,exist_ok=True)
            fd,tmp=tempfile.mkstemp(dir=dest.parent,prefix='.release-')
            try:
                with os.fdopen(fd,'wb') as out,z.open(i) as src: shutil.copyfileobj(src,out)
                os.replace(tmp,dest)
            finally:
                if os.path.exists(tmp): os.unlink(tmp)
        print('Backup:',backup)
    print(f'PASS: {len(entries)} release files verified, {len(changes)} installed/updated. Legacy and live database untouched.')
PY
for p in private_assets/music/battle/battle_one.mp3 db.sqlite3 .venv/ .local_backups/; do
  git check-ignore -q "$p" || { echo "STOP: $p is not ignored" >&2; exit 1; }
done
[[ -z "$(git ls-files -- private_assets db.sqlite3 .venv .local_backups)" ]] || { echo 'STOP: private runtime data is tracked in Git' >&2; exit 1; }
[[ "$MODE" != --prepare-only ]] || exit 0
[[ -x .venv/bin/python ]] || python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.in
python -m pip check
python manage.py migrate --noinput
chmod 600 db.sqlite3
python manage.py seed_game
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test game engine
python manage.py collectstatic --noinput
printf '\nPASS: installation and local checks complete. Open http://localhost:8008/\n'
exec python manage.py runserver 127.0.0.1:8008
