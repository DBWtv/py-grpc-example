from pydantic import BaseModel


class Nodes(BaseModel):
    id: int
    name: str
    editable: bool
