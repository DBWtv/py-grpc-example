from pydantic import BaseModel


class Nodes(BaseModel):
    id: int
    name: str
    editable: bool


class ItemsPayload(BaseModel):
    items: list[str]
