"""Atomic practice snapshots, export history and pair-scoped text permission."""

from contextlib import closing, contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import sqlite3
from uuid import UUID, uuid4

from . import tutor
from .events import Event, next_time, transitions
from .missions import SENSOR_A, SENSOR_B
from .practice import Action, Attempt, Conflict, Pair, Submit


@dataclass(frozen=True)
class Privacy:
    revision: int
    retain: bool


def _current(db, session):
    rows = {
        mission: (Attempt.model_validate_json(state), previous)
        for mission, state, previous in db.execute(
            "SELECT mission, state, previous FROM practice WHERE session=? AND mission IN (?, ?)",
            (session, SENSOR_A.id, SENSOR_B.id),
        )
    }
    if SENSOR_A.id not in rows:
        return None, None
    a, previous = rows[SENSOR_A.id]
    return Pair(a=a, b=rows.get(SENSOR_B.id, (None, None))[0]), previous


def _privacy(db, session):
    revision, retain = db.execute(
        "SELECT revision, retain FROM history WHERE session=?", (session,)
    ).fetchone()
    return Privacy(revision, bool(retain))


def _require_current(db, session, attempt):
    pair, _ = _current(db, session)
    if not pair or pair.current.id != attempt:
        raise Conflict


def _append(db, session, task, attempt, kind, *, selector=None, reason=None, recovered=False):
    public_id, = db.execute("SELECT public_id FROM history WHERE session=?", (session,)).fetchone()
    last = db.execute(
        "SELECT sequence, stamp FROM events WHERE session=? ORDER BY sequence DESC LIMIT 1", (session,)
    ).fetchone()
    stamp = next_time(datetime.fromisoformat(last[1]) if last else None)
    details = {}
    if kind == "predict":
        version = "unknown"
        if attempt.model_info:
            version = attempt.model_info.version
        elif selector is tutor.rules:
            version = tutor.RULES_VERSION
        elif selector is tutor.general:
            version = "general-v1"
        details.update(response=attempt.first, selector=version, question_id=attempt.question_id,
                       model=attempt.model_info, bank=tutor.BANK_VERSION if attempt.question_id else None)
    elif kind == "revise":
        details.update(response=attempt.revision)
    event = Event(schema_version=1, mode="practice", session_id=public_id, sequence=last[0] + 1 if last else 1,
                  event_id=uuid4(), recorded_at=stamp, origin="migration" if recovered else "live",
                  task_version=task, attempt_id=attempt.id, kind=kind, **details)
    # Text has exactly one home. It never enters the snapshot or structured JSON.
    db.execute(
        "INSERT INTO events(session, sequence, stamp, attempt, kind, payload, reason) VALUES(?,?,?,?,?,?,?)",
        (session, event.sequence, stamp.isoformat(), str(attempt.id), kind,
         event.model_dump_json(exclude_none=True), reason),
    )


def _new_history(db, session, pair, *, recovered=False):
    db.execute("INSERT INTO history(session, public_id) VALUES(?,?)", (session, str(uuid4())))
    for task, attempt in ((SENSOR_A.id, pair.a), (SENSOR_B.id, pair.b)):
        if attempt:
            for kind in transitions(attempt):
                _append(db, session, task, attempt, kind, recovered=recovered)


class PracticeStore:
    def __init__(self, path: Path, selector: tutor.Selector = tutor.rules):
        self.path = path
        self.selector = selector

    @contextmanager
    def _transaction(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("PRAGMA foreign_keys = ON")
            db.execute("PRAGMA secure_delete = ON")
            db.execute("BEGIN IMMEDIATE")
            yield db

    def initialise(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.exists():
            self.path.chmod(0o600)
        else:
            self.path.touch(mode=0o600)
        # Avoid persistent WAL copies of withdrawn reasons.
        with closing(sqlite3.connect(self.path)) as db:
            if db.execute("PRAGMA journal_mode = DELETE").fetchone()[0] != "delete":
                raise RuntimeError("Practice requires rollback journalling")
        with self._transaction() as db:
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
                version = 1
            if version == 1:
                db.execute("""
                    CREATE TABLE history (
                        session TEXT PRIMARY KEY, public_id TEXT UNIQUE NOT NULL,
                        revision INTEGER NOT NULL DEFAULT 0, retain INTEGER NOT NULL DEFAULT 0
                    )
                """)
                db.execute("""
                    CREATE TABLE events (
                        session TEXT NOT NULL REFERENCES history(session) ON DELETE CASCADE,
                        sequence INTEGER NOT NULL, stamp TEXT NOT NULL, attempt TEXT NOT NULL,
                        kind TEXT NOT NULL, payload TEXT NOT NULL, reason TEXT,
                        PRIMARY KEY(session, sequence), UNIQUE(session, attempt, kind)
                    )
                """)
                for session, in db.execute("SELECT session FROM practice WHERE mission=?", (SENSOR_A.id,)):
                    pair, _ = _current(db, session)
                    _new_history(db, session, pair, recovered=True)
                db.execute("PRAGMA user_version = 2")
            elif version != 2:
                raise RuntimeError("Unsupported practice database version")

    def load(self, session: str, command: Action | None = None) -> Pair:
        return self.step(session, command)[0]

    def step(self, session: str, command: Action | None = None, *, existing: bool = False) -> tuple[Pair, Privacy]:
        with self._transaction() as db:
            pair, previous = _current(db, session)
            if not pair:
                if command or existing:
                    raise Conflict
                pair = Pair(a=Attempt(id=uuid4()))
                db.execute("INSERT INTO practice(session, mission, state) VALUES(?,?,?)",
                           (session, SENSOR_A.id, pair.a.model_dump_json()))
                _new_history(db, session, pair)
            elif not db.execute("SELECT 1 FROM history WHERE session=?", (session,)).fetchone():
                _new_history(db, session, pair, recovered=True)

            privacy = _privacy(db, session)
            if not command or (command.action == "reset" and str(command.attempt) == previous):
                return pair, privacy
            updated = pair.advance(command, selector=self.selector)
            if updated == pair:
                return pair, privacy

            task = SENSOR_B.id if updated.b else SENSOR_A.id
            if command.action == "reset":
                previous = str(command.attempt)
                db.execute("DELETE FROM practice WHERE session=? AND mission=?", (session, SENSOR_B.id))
                db.execute("DELETE FROM history WHERE session=?", (session,))
                _new_history(db, session, updated)
                privacy = _privacy(db, session)
            else:
                reason = None
                if isinstance(command, Submit) and command.export_revision is not None:
                    if not privacy.retain or command.export_revision != privacy.revision:
                        raise Conflict
                    reason = command.reason
                kind = "start" if command.action == "next" else command.action
                _append(db, session, task, updated.current, kind, selector=self.selector, reason=reason)
            db.execute(
                "INSERT INTO practice(session, mission, state, previous) VALUES(?, ?, ?, ?) "
                "ON CONFLICT(session, mission) DO UPDATE SET state=excluded.state, previous=excluded.previous",
                (session, task, updated.current.model_dump_json(), None if updated.b else previous),
            )
            return updated, privacy

    def permission(self, session: str, attempt: UUID, revision: int, retain: bool) -> Privacy:
        with self._transaction() as db:
            _require_current(db, session, attempt)
            current = _privacy(db, session)
            if current.retain == retain:
                return current
            if current.revision != revision:
                raise Conflict
            db.execute("UPDATE history SET retain=?, revision=revision+1 WHERE session=?", (retain, session))
            if not retain:
                db.execute("UPDATE events SET reason=NULL WHERE session=?", (session,))
            return _privacy(db, session)

    def delete(self, session: str, attempt: UUID):
        with self._transaction() as db:
            _require_current(db, session, attempt)
            db.execute("DELETE FROM history WHERE session=?", (session,))
            db.execute("DELETE FROM practice WHERE session=?", (session,))

    def evidence(self, session: str, attempt: Attempt, *, native: bool, capture: bool):
        """Attach the first prepared view only. A concurrent reset/deletion wins."""
        kind = "keep" if attempt.revision == "keep" else "revise"
        if attempt.finished:
            kind = "finish"
        key = (session, str(attempt.id), kind)
        with self._transaction() as db:
            row = db.execute("SELECT payload FROM events WHERE session=? AND attempt=? AND kind=?", key).fetchone()
            if not row:
                return
            event = Event.model_validate_json(row[0])
            if event.engine or event.origin != "live":
                return
            ref = "examples-v1"
            if attempt.finished:
                ref = "debrief-v1" if event.task_version == SENSOR_A.id else "pair-v1"
            enriched = Event.model_validate(event.model_dump() | dict(
                evidence_id=ref, engine="native-checked" if native else "python",
                capture="p22-captured-a" if capture else None,
            ))
            db.execute("UPDATE events SET payload=? WHERE session=? AND attempt=? AND kind=?",
                       (enriched.model_dump_json(exclude_none=True), *key))

    def export(self, session: str, attempt: UUID) -> list[Event]:
        with self._transaction() as db:
            _require_current(db, session, attempt)
            consent = _privacy(db, session)
            events = []
            for payload, reason in db.execute(
                "SELECT payload, reason FROM events WHERE session=? ORDER BY sequence", (session,)
            ):
                event = Event.model_validate_json(payload)
                if consent.retain and reason:
                    event = Event.model_validate(event.model_dump() | dict(
                        reason=reason, purpose="personal-export-v1",
                    ))
                events.append(event)
            return events
