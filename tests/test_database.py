"""Keep existing databases as private as a fresh installation."""

from contextlib import closing
import os
import sqlite3
from stat import S_IMODE

import pytest

from optilearn.store import PracticeStore
from optilearn.study_store import StudyStore


@pytest.mark.parametrize("store", [PracticeStore, StudyStore])
def test_reopen_private_database(tmp_path, store):
    path = tmp_path / "existing.sqlite3"
    store(path).initialise()
    with closing(sqlite3.connect(path)) as db:
        version = db.execute("PRAGMA user_version").fetchone()
        assert db.execute("PRAGMA journal_mode=WAL").fetchone() == ("wal",)
    path.chmod(0o644)
    store(path).initialise()
    if os.name == "posix":
        assert S_IMODE(path.stat().st_mode) == 0o600
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("PRAGMA journal_mode").fetchone() == ("delete",)
        assert db.execute("PRAGMA user_version").fetchone() == version
