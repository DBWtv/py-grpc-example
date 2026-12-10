from contextlib import contextmanager
import sqlite3
from pathlib import Path
import traceback
from typing import Iterable
from entity import Iteration

DB_PATH = Path(__file__.replace('db.py', '')) / 'db.sqlite'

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


def get_rows() -> Iterable[Iteration]:
    with get_db_connection() as con:
        cur = con.cursor()
        res = cur.execute('select id, name, status from iteration;')
        rows = res.fetchall()
        iterations = []
        for row in rows:
            iterations.append(Iteration(
                id=row[0],
                name=row[1],
                status=row[2],
            ))
    return iterations


def get_status(id: int) -> int:
    with get_db_connection() as con:
        cur = con.cursor()
        res = cur.execute(
            'select status from iteration where id = :id', {'id': id})
        row = res.fetchone()
        if row is None:
            return None
        return row[0]


def upd_status(id: int, st: int):
    with get_db_connection() as con:
        cur = con.cursor()
        cur.execute(
            '''UPDATE iteration
               SET status = :status
               WHERE id = :id
            ''',
            {
                'id': id,
                'status': st,
            }
        )
        con.commit()


if __name__ == '__main__':
    print(get_rows())
