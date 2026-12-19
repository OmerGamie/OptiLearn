"""One local practice attempt per browser and mission."""

from contextlib import closing
from pathlib import Path
import sqlite3
from uuid import uuid4

from . import tutor
from .missions import SENSOR_A, SENSOR_B
from .practice import Action, Attempt, Conflict, Pair


class PracticeStore:
    def __init__(self, path: Path, selector: tutor.Selector = tutor.rules):
        self.path = path
        self.selector = selector

    def initialise(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version == 0:
                db.execute("""
                    CREATE TABLE practice (
                        session TEXT NOT NULL,
                        mission TEXT NOT NULL,
                        state TEXT NOT NULL,
                        previous TEXT,
                        PRIMARY KEY (session, mission)
                    )
                """)
                db.execute("PRAGMA user_version = 1")
            elif version != 1:
                raise RuntimeError("Unsupported practice database version")

    def load(self, session: str, command: Action | None = None) -> Pair:
        # Read and update both missions under one lock, including on replay.
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            rows = {
                mission: (Attempt.model_validate_json(state), previous)
                for mission, state, previous in db.execute(
                    "SELECT mission, state, previous FROM practice "
                    "WHERE session=? AND mission IN (?, ?)",
                    (session, SENSOR_A.id, SENSOR_B.id),
                )
            }
            if SENSOR_A.id not in rows:
                if command:
                    raise Conflict
                a = Attempt(id=uuid4())
                db.execute(
                    "INSERT INTO practice(session, mission, state) VALUES(?, ?, ?)",
                    (session, SENSOR_A.id, a.model_dump_json()),
                )
                return Pair(a=a)

            a, previous = rows[SENSOR_A.id]
            pair = Pair(a=a, b=rows.get(SENSOR_B.id, (None, None))[0])
            if not command or (command.action == "reset" and str(command.attempt) == previous):
                return pair

            updated = pair.advance(command, selector=self.selector)
            if updated == pair:
                return pair
            if command.action == "reset":
                previous = str(command.attempt)
                db.execute("DELETE FROM practice WHERE session=? AND mission=?", (session, SENSOR_B.id,))
            mission = SENSOR_B if updated.b else SENSOR_A
            db.execute(
                "INSERT INTO practice(session, mission, state, previous) VALUES(?, ?, ?, ?) "
                "ON CONFLICT(session, mission) DO UPDATE SET state=excluded.state, previous=excluded.previous",
                (session, mission.id, updated.current.model_dump_json(), None if updated.b else previous),
            )
            return updated
