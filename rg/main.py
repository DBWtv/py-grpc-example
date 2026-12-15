from typing import Iterable
import json
import logging
import time

import uvicorn
from fastapi import FastAPI
from schema import ItemsPayload, Nodes
from db import get_rows, gt_status
from grpc_iim import IIMClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("rg")

app = FastAPI()


@app.get("/nodes")
async def get_nodes(id: int) -> Iterable[Nodes]:
    started = time.perf_counter()
    nodes = get_rows()
    status = gt_status(id=id)
    nd = []
    for node in nodes:
        nd.append(Nodes(
            id=node.id,
            name=node.name,
            editable=True if status == 1 else False,
        ))
    payload = [n.model_dump() for n in nd]
    duration_ms = (time.perf_counter() - started) * 1000
    resp_bytes = len(json.dumps(payload, ensure_ascii=False).encode("utf-8"))
    logger.info(
        "handler /nodes id=%s duration_ms=%.3f resp_bytes=%s status=%s",
        id,
        duration_ms,
        resp_bytes,
        status,
    )
    return nd


@app.get("/nodes-grpc")
async def get_nodes(id: int) -> Iterable[Nodes]:
    started = time.perf_counter()
    nodes = get_rows()
    status = IIMClient().get_status(id=id)
    nd = []
    for node in nodes:
        nd.append(Nodes(
            id=node.id,
            name=node.name,
            editable=True if status["status"] == 1 else False,
        ))
    payload = [n.model_dump() for n in nd]
    duration_ms = (time.perf_counter() - started) * 1000
    resp_bytes = len(json.dumps(payload, ensure_ascii=False).encode("utf-8"))
    logger.info(
        "handler /nodes-grpc id=%s duration_ms=%.3f resp_bytes=%s grpc_status=%s",
        id,
        duration_ms,
        resp_bytes,
        status,
    )
    return nd


@app.post("/log-items")
async def log_items():
    started = time.perf_counter()
    count = IIMClient().log_items()
    body = {"status": "Ok"}
    logger.info(
        "handler /log-items duration_ms=%.3f count=%s",
        (time.perf_counter() - started) * 1000,
        count,
    )
    return body

if __name__ == '__main__':
    uvicorn.run(
        'main:app',
        reload=True,
        port=8001,
    )
