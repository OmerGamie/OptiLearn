"""Local file safeguards shared by two otherwise separate databases."""

from contextlib import closing
from pathlib import Path
import sqlite3


def prepare_database(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.chmod(0o600)
    else:
        path.touch(mode=0o600)
    # Avoid persistent WAL copies of withdrawn explanations, including on reopen.
    with closing(sqlite3.connect(path)) as db:
        if db.execute("PRAGMA journal_mode = DELETE").fetchone()[0] != "delete":
            raise RuntimeError("OptiLearn requires rollback journalling")
