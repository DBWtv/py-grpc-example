from http import HTTPStatus
import json
import logging
import time
import traceback
from typing import Iterable

import threading

import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from db import (
    get_rows,
    get_status,
    upd_status,
)
from schema import (
    Iteration,
    ChangeStatus,
)
from grpc_wrk import serve

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("iim")

app = FastAPI()


@app.get("/list")
async def get_rows_list() -> Iterable[Iteration]:
    started = time.perf_counter()
    rows = get_rows()
    payload = [r.model_dump() for r in rows]
    duration_ms = (time.perf_counter() - started) * 1000
    resp_bytes = len(json.dumps(payload, ensure_ascii=False).encode("utf-8"))
    logger.info("handler /list duration_ms=%.3f resp_bytes=%s count=%s", duration_ms, resp_bytes, len(rows))
    return rows


@app.post("/change-status")
async def change_status(payload: ChangeStatus):
    started = time.perf_counter()
    cur_st = get_status(payload.id)
    if cur_st is None:
        return JSONResponse(
            status_code=HTTPStatus.NOT_FOUND,
        )
    if cur_st == 2:
        body = {'status': 'maximum state'}
        logger.info(
            "handler /change-status id=%s duration_ms=%.3f req_bytes=%s resp_bytes=%s status_code=%s",
            payload.id,
            (time.perf_counter() - started) * 1000,
            len(json.dumps(payload.model_dump(), ensure_ascii=False).encode("utf-8")),
            len(json.dumps(body, ensure_ascii=False).encode("utf-8")),
            HTTPStatus.CONFLICT,
        )
        return JSONResponse(
            content=body,
            status_code=HTTPStatus.CONFLICT
        )
    cur_st = cur_st + 1
    upd_status(
        id=payload.id,
        st=cur_st,
    )
    body = {'status': 'ok'}
    logger.info(
        "handler /change-status id=%s duration_ms=%.3f req_bytes=%s resp_bytes=%s status_code=%s",
        payload.id,
        (time.perf_counter() - started) * 1000,
        len(json.dumps(payload.model_dump(), ensure_ascii=False).encode("utf-8")),
        len(json.dumps(body, ensure_ascii=False).encode("utf-8")),
        200,
    )
    return body


@app.get("/status")
async def get_status_router(id: int) -> int:
    started = time.perf_counter()
    st = get_status(id=id)
    body = json.dumps(st).encode("utf-8")
    logger.info(
        "handler /status id=%s duration_ms=%.3f resp_bytes=%s status=%s",
        id,
        (time.perf_counter() - started) * 1000,
        len(body),
        st,
    )
    return st


def run_grpc():
    try:
        serve()
    except Exception:
        print(traceback.format_exc())


if __name__ == '__main__':
    grpc_thread = threading.Thread(
        target=run_grpc,
        daemon=True,
        name='grpc-server'
    )
    grpc_thread.start()

    uvicorn.run('main:app', reload=True)
