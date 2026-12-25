from dataclasses import dataclass, field
from typing import Any


@dataclass(order=True)
class Event:

    time: float
    sequence: int

    event_type: str = field(compare=False)
    data: Any = field(compare=False)