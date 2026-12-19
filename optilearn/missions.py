"""Public practice material, shared by the two sensor missions."""

from pydantic import BaseModel, ConfigDict

from .reference import Storage

READINGS = (2, 3, 4)
EXAMPLES = (("Three readings", READINGS), ("One reading", (2,)), ("No readings", ()))


class Mission(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    letter: str
    storage: Storage
    factor: int | None
    contract: str

    @property
    def shared(self) -> bool:
        return self.storage is Storage.SHARED


SENSOR_A = Mission(
    id="sensor-a-v1",
    letter="A",
    storage=Storage.SEPARATE,
    factor=2,
    contract="The factor is stored separately from the array. No other code modifies it.",
)
SENSOR_B = Mission(
    id="sensor-b-v1",
    letter="B",
    storage=Storage.SHARED,
    factor=None,
    contract="In each loop, factor points to out[0] in that loop’s own array.",
)
