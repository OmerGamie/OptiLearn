"""Dedicated SQLite file for synthetic runs, with no access to personal exports."""

from contextlib import closing, contextmanager
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from uuid import uuid4

from . import local_tutor, tutor
from .events import next_time
from .missions import SENSOR_A, SENSOR_B
from .practice import Action, Conflict, Submit
from .rubric import score
from .study import Assessment, Control, Run, Start, allocate

DATABASE = Path(__file__).resolve().parents[1] / "data" / "synthetic-study.sqlite3"


class StudyStore:
    def __init__(self, path: Path = DATABASE):
        self.path = path
        self.model = local_tutor.load()

    @contextmanager
    def transaction(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA secure_delete=ON")
            db.execute("BEGIN IMMEDIATE")
            yield db

    def initialise(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.touch(mode=0o600)
        with self.transaction() as db:
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version == 1:
                return
            if version != 0:
                raise RuntimeError("Unsupported synthetic study schema")
            db.execute("""CREATE TABLE runs(
                slot INTEGER PRIMARY KEY AUTOINCREMENT, session TEXT UNIQUE NOT NULL,
                participant TEXT UNIQUE NOT NULL, state TEXT NOT NULL)""")
            db.execute("""CREATE TABLE steps(
                participant TEXT REFERENCES runs(participant) ON DELETE CASCADE,
                sequence INTEGER NOT NULL, event_id TEXT UNIQUE NOT NULL, stamp TEXT NOT NULL,
                kind TEXT NOT NULL, attempt TEXT NOT NULL, details TEXT NOT NULL,
                PRIMARY KEY(participant,sequence), UNIQUE(participant,attempt,kind))""")
            db.execute("""CREATE TABLE responses(
                code TEXT PRIMARY KEY REFERENCES steps(event_id) ON DELETE CASCADE,
                task TEXT NOT NULL, decision TEXT, decision_point INTEGER,
                has_reason INTEGER NOT NULL, explanation TEXT)""")
            db.execute("""CREATE TABLE ratings(
                code TEXT REFERENCES responses(code) ON DELETE CASCADE,
                reviewer TEXT NOT NULL, dependency INTEGER NOT NULL, justification INTEGER NOT NULL,
                PRIMARY KEY(code,reviewer))""")
            db.execute("PRAGMA user_version=1")

    @staticmethod
    def _load(db, session):
        row = db.execute("SELECT state FROM runs WHERE session=?", (session,)).fetchone()
        return Run.model_validate_json(row[0]) if row else None

    def get(self, session):
        with self.transaction() as db:
            return self._load(db, session)

    @staticmethod
    def _append(db, run, updated, kind, *, attempt=None, **fields):
        pid, code = str(run.id), str(uuid4())
        last = db.execute("SELECT sequence,stamp FROM steps WHERE participant=? ORDER BY sequence DESC LIMIT 1",
                          (pid,)).fetchone()
        stamp = next_time(datetime.fromisoformat(last["stamp"]) if last else None)
        data = dict(version=1, mode="synthetic", protocol=run.protocol, condition=run.allocation.condition,
                    phase=run.phase, form=run.form, simulated_day=run.day, **fields)
        db.execute("INSERT INTO steps VALUES(?,?,?,?,?,?,?)",
                   (pid, last["sequence"] + 1 if last else 1, code, stamp.isoformat(), kind,
                    str(attempt or run.step), json.dumps(data)))
        db.execute("UPDATE runs SET state=? WHERE participant=?", (updated.model_dump_json(), pid))
        return code

    def start(self, session: str, command: Start) -> Run:
        with self.transaction() as db:
            saved = self._load(db, session)
            if saved:
                return saved
            # AUTOINCREMENT never reuses a withdrawn slot. Serialise the draw and its save.
            slot = db.execute("SELECT coalesce((SELECT seq FROM sqlite_sequence WHERE name='runs'),0)+1").fetchone()[0]
            run = Run(allocation=allocate(slot), review=command.review)
            db.execute("INSERT INTO runs VALUES(?,?,?,?)",
                       (slot, session, str(run.id), run.model_dump_json()))
            self._append(db, run, run, "start", allocation=run.allocation.model_dump(), review=run.review)
            return run

    def respond(self, session: str, command: Assessment) -> Run:
        with self.transaction() as db:
            run = self._load(db, session)
            if not run:
                raise Conflict
            updated = run.answered(command.step)
            result = score(run.item, command.decision, has_reason=bool(command.reason))
            code = self._append(db, run, updated, "answer", task_version=run.item, position=run.index + 1)
            db.execute("INSERT INTO responses VALUES(?,?,?,?,?,?)",
                       (code, run.item, command.decision, result.decision, result.has_reason,
                        command.reason if run.review and command.reason else None))
            return updated

    def practice(self, session: str, command: Action) -> Run:
        with self.transaction() as db:
            run = self._load(db, session)
            if not run or run.phase != "practice" or command.action == "reset":
                raise Conflict
            if isinstance(command, Submit) and command.export_revision is not None:
                raise Conflict
            selector = self.model if run.allocation.condition == "targeted" else tutor.general
            pair = run.pair.advance(command, selector=selector)
            if pair == run.pair:
                return run
            current = pair.current
            fields = {"task_version": SENSOR_B.id if pair.b else SENSOR_A.id}
            if isinstance(command, Submit):
                fields.update(answer=command.answer.model_dump(), submission=str(command.submission))
            if command.action == "predict":
                info = current.model_info
                fields.update(question_id=current.question_id, bank=tutor.BANK_VERSION,
                              selector=info.version if info else "general-v1",
                              model=info.model_dump() if info else None)
            updated = run.move(pair=pair)
            self._append(db, run, updated, command.action, attempt=current.id, **fields)
            return updated

    def evidence(self, run: Run, *, native: bool, capture: bool):
        attempt = run.pair.current
        kind = "keep" if attempt.revision == "keep" else "revise"
        ref = "examples-v1"
        if attempt.finished:
            kind = "finish"
            ref = "pair-v1" if run.pair.b else "debrief-v1"
        with self.transaction() as db:
            row = db.execute("SELECT event_id,details FROM steps WHERE participant=? AND attempt=? AND kind=?",
                             (str(run.id), str(attempt.id), kind)).fetchone()
            if not row:
                return
            data = json.loads(row["details"])
            if "engine" not in data:
                data.update(engine="native-checked" if native else "python", evidence_id=ref,
                            capture="p22-captured-a" if capture and native and ref == "debrief-v1" else None)
                db.execute("UPDATE steps SET details=? WHERE event_id=?", (json.dumps(data), row["event_id"]))

    def control(self, session: str, change: Control) -> Run | None:
        with self.transaction() as db:
            run = self._load(db, session)
            if not run or change.step != run.step:
                raise Conflict
            if change.action == "withdraw":
                db.execute("DELETE FROM runs WHERE session=?", (session,))
                return None
            updated = run.control(change)
            if change.action == "revoke":
                codes = "SELECT event_id FROM steps WHERE participant=?"
                db.execute(f"DELETE FROM ratings WHERE code IN ({codes})", (str(run.id),))
                db.execute(f"UPDATE responses SET explanation=NULL WHERE code IN ({codes})", (str(run.id),))
            self._append(db, run, updated, change.action, next_day=updated.day)
            return updated
