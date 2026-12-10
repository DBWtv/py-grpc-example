from dataclasses import dataclass


@dataclass
class Iteration:
    id: int
    name: str
    status: int
