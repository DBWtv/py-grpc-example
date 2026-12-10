from pydantic import BaseModel


class Iteration(BaseModel):
    id: int
    name: str
    status: int


class ChangeStatus(BaseModel):
    id: int
