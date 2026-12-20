"""Unaided items only. No keys, scoring, presentation order or web routes."""

from pathlib import Path

from pydantic import BaseModel, ConfigDict


class Item(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    title: str
    storage: str
    listing: str
    inputs: str = (
        "Compare the final arrays for C11 in ordinary single-threaded memory. "
        "Each run starts from its own identical, initialised storage and uses its own pointers. "
        "The array has n elements (0–8). Every initial number is an integer from 0 to 99. "
        "For n = 0 both pointers still have valid backing storage. "
        "Only the code shown runs."
    )
    question: str = (
        "Does the proposal preserve the result for every permitted input? "
        "Identify the repeated read and which write, if any, could affect a later read. "
        "Explain why for all inputs or give a permitted input and show where the results differ."
    )
    choices: tuple[str, ...] = ("Safe", "Unsafe", "Unsure")


def _item(version: str, title: str, storage: str, source: str) -> Item:
    listing = (Path(__file__).parent / "items" / source).read_text(encoding="utf-8")
    return Item(id=version, title=title, storage=storage, listing=listing)


_ITEMS = (
    _item("points-37-v1", "Tournament scores", "bonus points to a separate uint32_t cell.", "points.c"),
    _item("points-62-v1", "Tournament scores", "For n > 0, bonus = &points[0].", "points.c"),
    _item("samples-18-v1", "Sensor trim", "For n > 0, trim = &samples[0].", "samples.c"),
    _item("samples-54-v1", "Sensor trim", "trim points to a separate uint32_t cell.", "samples.c"),
    _item("prices-v1", "Warehouse prices", "For n > 0, fee = &prices[n - 1].", "prices.c"),
    _item("frames-v1", "Frame timings", "For n > 0, delay = &frames[n - 1].", "frames.c"),
    _item("bins-v1", "Packing counts", "For n > 0, extra = &bins[0].", "bins.c"),
    _item("levels-v1", "Audio levels", "For n > 0, lift = &levels[0].", "levels.c"),
)
ITEMS = {item.id: item for item in _ITEMS}

# Membership only. The simulation assigns both orders independently of this catalogue.
FORMS = {
    "baseline": frozenset({"points-37-v1", "points-62-v1"}),
    "retention": frozenset({"samples-18-v1", "samples-54-v1"}),
    "transfer-x": frozenset({"prices-v1", "frames-v1"}),
    "transfer-y": frozenset({"levels-v1", "bins-v1"}),
}
