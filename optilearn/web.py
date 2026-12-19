"""Loopback practice lab serving the sensor pair."""

from contextlib import asynccontextmanager
import os
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import CLexer

from . import local_tutor, tutor
from .benchmark import captured_demo
from .missions import EXAMPLES, READINGS, SENSOR_A, SENSOR_B, Mission
from .native import NativeError, check
from .practice import Action, Conflict
from .reference import MAX_LENGTH, MAX_VALUE, compare
from .store import PracticeStore

ROOT = Path(__file__).parent
COOKIE = "optilearn_practice"
HEADERS = {
    "Cache-Control": "no-store",
    "Content-Security-Policy": (
        "default-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"
    ),
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.store.initialise()
    yield


def configured_selector() -> tutor.Selector:
    name = os.getenv("OPTILEARN_TUTOR", "rules")
    if name == "local":
        return local_tutor.load()
    return tutor.rules if name == "rules" else tutor.general


app = FastAPI(openapi_url=None, lifespan=lifespan)
app.state.store = PracticeStore(ROOT.parent / "data" / "practice.sqlite3", selector=configured_selector())
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
templates = Jinja2Templates(directory=ROOT / "templates")

# The only source is the fixed, local listing. Pygments escapes its C tokens.
headers, original, candidate = (ROOT / "sensor.c").read_text(encoding="utf-8").strip().split("\n\n")


def _lines(source: str) -> list[str]:
    return highlight(source, CLexer(), HtmlFormatter(nowrap=True)).splitlines()


LISTINGS = (
    ("Original", _lines(original), {3}),
    ("Proposed", _lines(candidate), {2, 3, 5}),
)


@app.exception_handler(RequestValidationError)
async def invalid_input(request: Request, exc: RequestValidationError):
    # FastAPI's default error body can echo the submitted explanation.
    return PlainTextResponse("Check the form fields.", status_code=422, headers=HEADERS)


def _view(request: Request, command: Action | None = None) -> HTMLResponse:
    if request.query_params:
        return PlainTextResponse("Unexpected practice parameters.", status_code=422, headers=HEADERS)
    cookie = request.cookies.get(COOKIE)
    session = cookie or uuid4().hex
    try:
        pair = request.app.state.store.load(session, command)
    except Conflict:
        return HTMLResponse("Reload to resume the current attempt.", status_code=409, headers=HEADERS)

    mission = SENSOR_B if pair.b else SENSOR_A
    attempt = pair.current
    question = None
    if attempt.stage == "review":
        question = tutor.resume(mode="practice", task_id=mission.id, stage=attempt.stage,
                                question_id=attempt.question_id)
    results = bool(pair.b and pair.b.finished)
    examples = []
    comparisons = {}
    native_error = None

    def investigate(item: Mission, readings: tuple[int, ...]):
        nonlocal native_error
        if native_error is None:
            try:
                return check(readings, storage=item.storage, factor=item.factor)
            except NativeError as exc:
                # One failed check puts the entire view in reference-only mode.
                native_error = str(exc)
        return compare(readings, storage=item.storage, factor=item.factor)

    if results:
        for item in (SENSOR_A, SENSOR_B):
            comparisons[item.letter] = investigate(item, READINGS)
        comparisons["single"] = investigate(SENSOR_B, READINGS[:1])
    elif attempt.final:
        for label, readings in EXAMPLES:
            trace = investigate(mission, readings)
            examples.append((label, readings, trace))
    sample = None
    if (mission is SENSOR_A and attempt.finished and native_error is None and examples
            and all(trace.first_divergence is None for _, _, trace in examples)):
        sample = captured_demo()

    response = templates.TemplateResponse(
        request=request,
        name="lab.html" if command else "mission.html",
        context={
            "mission": mission,
            "readings": READINGS,
            "pair": pair,
            "results": comparisons,
            "native_error": native_error,
            "sample": sample,
            "max_length": MAX_LENGTH,
            "max_value": MAX_VALUE,
            "headers": headers,
            "listings": LISTINGS,
            "attempt": attempt,
            "question": question,
            "local_ai": tutor.is_local(request.app.state.store.selector),
            "stage": attempt.stage,
            "examples": examples,
        },
        headers=HEADERS,
    )
    if not cookie:
        response.set_cookie(COOKIE, session, httponly=True, samesite="strict")
    return response


@app.get("/", response_class=HTMLResponse)
def mission(request: Request) -> HTMLResponse:
    return _view(request)


@app.post("/practice", response_class=HTMLResponse)
def practice(request: Request, command: Action) -> HTMLResponse:
    return _view(request, command)
