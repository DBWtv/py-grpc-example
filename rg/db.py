from contextlib import contextmanager
import logging
import sqlite3
import time
import traceback
from pathlib import Path
from typing import Iterable

import requests

from entity import Node

DB_PATH = Path(__file__.replace('db.py', '')) / 'db.sqlite'
logger = logging.getLogger("rg.http")

print(DB_PATH)


@contextmanager
def get_db_connection():
    con = sqlite3.connect(DB_PATH)
    try:
        yield con
    except:
        print(traceback.format_exc())
        raise
    finally:
        con.close()


def get_rows() -> Iterable[Node]:
    with get_db_connection() as con:
        cur = con.cursor()
        res = cur.execute('select id, name from node;')
        rows = res.fetchall()
        nodes = []
        for row in rows:
            nodes.append(
                Node(
                    id=row[0],
                    name=row[1],
                )
            )
    return nodes


def gt_status(id: int) -> int:
    url = 'http://localhost:8000/status'
    started = time.perf_counter()
    resp = requests.get(url=url, params={'id': id})
    elapsed_ms = (time.perf_counter() - started) * 1000
    req_bytes = len(resp.request.url.encode("utf-8")) + sum(
        len(k) + len(str(v)) for k, v in resp.request.headers.items()
    )
    resp_bytes = len(resp.content)
    logger.info(
        "http GET %s id=%s duration_ms=%.3f req_bytes~=%s resp_bytes=%s status_code=%s body=%s",
        url,
        id,
        elapsed_ms,
        req_bytes,
        resp_bytes,
        resp.status_code,
        resp.text,
    )
    st = resp.json()
    return st


if __name__ == '__main__':
    print(get_rows())
