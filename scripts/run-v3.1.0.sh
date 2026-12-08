#!/usr/bin/env bash
set -euo pipefail
umask 077
ZIP="$(realpath "${1:?Usage: bash installer ZIP [--prepare-only]}")"
MODE="${2:-}"
cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
[[ -f manage.py && -f lost_shadows/settings.py ]] || { echo 'Run inside the Lost Shadows repository root.' >&2; exit 1; }
export ZIP
python3 - <<'PY2'
import datetime, hashlib, json, os, pathlib, shutil, sqlite3, stat, tempfile, zipfile
root=pathlib.Path.cwd().resolve()
sha=lambda data:hashlib.sha256(data).hexdigest()
manifest_name='scripts/release-v3.1.0-manifest.json'
with zipfile.ZipFile(os.environ['ZIP']) as z:
    if z.testzip() is not None: raise SystemExit('Corrupt release archive')
    manifest=json.loads(z.read(manifest_name))
    entries=[i for i in z.infolist() if not i.is_dir()]
    if len({i.filename for i in entries})!=len(entries): raise SystemExit('Duplicate archive entry')
    if {i.filename for i in entries}!={*manifest['files'], manifest_name}: raise SystemExit('Unexpected release file set')
    changes=[]
    for i in entries:
        p=pathlib.PurePosixPath(i.filename)
        if p.is_absolute() or '..' in p.parts or '\\' in i.filename or stat.S_ISLNK(i.external_attr>>16):
            raise SystemExit('Unsafe archive entry')
        if p.parts[0] not in ('engine','game','lost_shadows','docs','scripts','.gitignore','manage.py','requirements.in','requirements-art.in','README.md') and not p.name.startswith('PATCH_NOTES'):
            raise SystemExit(f'Unmanaged release path: {p}')
        dest=root.joinpath(*p.parts)
        if dest.is_symlink() or not dest.resolve().is_relative_to(root):
            raise SystemExit(f'Unsafe destination {p}')
        payload=z.read(i); digest=sha(payload)
        info=manifest['files'].get(i.filename, {})
        if i.filename!=manifest_name and digest!=info['sha256']:
            raise SystemExit(f'Hash mismatch in archive: {p}')
        if dest.exists():
            if not dest.is_file(): raise SystemExit(f'Not a regular file: {p}')
            old=sha(dest.read_bytes())
            if old==digest: continue
            allowed={v for k,v in info.items() if k.startswith('from_') and v}
            if old not in allowed:
                raise SystemExit(f'Local file differs: {p}. Preserve edits before retrying.')
        changes.append((i,dest))
    if manifest.get('remove'): raise SystemExit('This upgrade does not remove any artwork.')
    removals=[]
    for rel, expected in manifest.get('remove',{}).items():
        p=pathlib.PurePosixPath(rel)
        if p.is_absolute() or '..' in p.parts or p.parts[:3]!=('game','static','game') or not (p.name.startswith('battle-composite-') or p.name.startswith('monster-')):
            raise SystemExit(f'Unsafe removal path {rel}')
        dest=root.joinpath(*p.parts)
        if not dest.resolve().is_relative_to(root) or dest.is_symlink(): raise SystemExit(f'Unsafe removal destination {rel}')
        if dest.exists():
            if not dest.is_file() or sha(dest.read_bytes())!=expected: raise SystemExit(f'Local asset differs: {rel}. Preserve edits before retrying.')
            removals.append(dest)
    backup=root/'.local_backups'/('before-v3.1.0-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    if changes or removals:
        backup.mkdir(parents=True,mode=0o700)
        db=root/'db.sqlite3'
        if db.exists():
            with sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True) as src, sqlite3.connect(backup/'db.sqlite3') as dst:
                src.backup(dst)
                if dst.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
                    raise SystemExit('Database backup integrity failed. Nothing installed.')
            (backup/'db.sqlite3').chmod(0o600)
        for i,dest in changes:
            if dest.exists():
                target=backup/'source'/dest.relative_to(root)
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(dest,target)
        for dest in removals:
            target=backup/'source'/dest.relative_to(root)
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(dest,target)
        for i,dest in changes:
            dest.parent.mkdir(parents=True,exist_ok=True)
            fd,tmp=tempfile.mkstemp(dir=dest.parent,prefix='.release-')
            try:
                with os.fdopen(fd,'wb') as out, z.open(i) as src:
                    shutil.copyfileobj(src,out)
                os.replace(tmp,dest)
            finally:
                if os.path.exists(tmp): os.unlink(tmp)
        for dest in removals:dest.unlink()
        print('Backup:', backup)
    print(f'PASS: {len(entries)} release files verified, {len(changes)} installed/updated; {len(removals)} obsolete assets removed.')
PY2
[[ "$MODE" != --prepare-only ]] || exit 0
[[ -x .venv/bin/python ]] || python3 -m venv .venv
source .venv/bin/activate
python -c 'import django, PIL; assert django.VERSION[:2] == (6, 0)' || python -m pip install -r requirements.in -r requirements-art.in
python -m pip check
python scripts/audit_battle_art.py --require-complete
python manage.py migrate --noinput
chmod 600 db.sqlite3 || true
python manage.py seed_game
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test game engine
python scripts/test_art_workers.py
python scripts/test_artwork_studio.py
if command -v node >/dev/null; then node scripts/test_presentation.js; fi
python manage.py collectstatic --noinput --clear
printf '
PASS: installation and local checks complete. Open http://localhost:8008/
'
exec python manage.py runserver 127.0.0.1:8008
