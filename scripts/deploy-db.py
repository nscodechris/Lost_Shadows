"""Stopped-data SQLite backup and pre-exposure restore. Never restore a live DB."""
import os
import re
import shutil
import sqlite3
import sys
from pathlib import Path

db = Path("/data/db.sqlite3")
def main():
    action = sys.argv[1]
    if action == "compatible":
        import django
        django.setup()
        from django.db import connection
        from django.db.migrations.executor import MigrationExecutor
        executor = MigrationExecutor(connection)
        applied = set(executor.loader.applied_migrations)
        known = set(executor.loader.disk_migrations)
        if applied - known or executor.migration_plan(executor.loader.graph.leaf_nodes()):
            raise SystemExit("Previous image and database migrations differ")
        print("PASS: previous image recognizes applied migrations")
        return
    name = sys.argv[2]
    if not re.fullmatch(r"(before|rollback)-[0-9]+", name):
        raise SystemExit("Invalid backup name")
    backup = Path("/backups") / name
    if action == "backup":
        backup.mkdir(mode=0o700)
        if not db.exists():
            (backup / "initial-empty").touch()
        else:
            with sqlite3.connect(db) as source, sqlite3.connect(backup / "db.sqlite3") as dest:
                source.backup(dest)
                if dest.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                    raise RuntimeError("Backup integrity failed")
        print("SQLite backup created:", backup)
    elif action == "restore":
        if (backup / "initial-empty").exists():
            db.unlink(missing_ok=True)
        else:
            original = backup / "db.sqlite3"
            if not original.is_file():
                raise RuntimeError("Backup is missing")
            tmp = db.with_suffix(".restore")
            shutil.copyfile(original, tmp)
            os.replace(tmp, db)
        for suffix in ("-wal", "-shm", "-journal"):
            Path(str(db) + suffix).unlink(missing_ok=True)
        print("Stopped-data backup restored")
    else:
        raise SystemExit("Unknown action")
if __name__ == "__main__":
    main()
