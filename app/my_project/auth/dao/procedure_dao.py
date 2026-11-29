from datetime import date, datetime
from decimal import Decimal

import pymysql

from ... import db


class ProcedureError(Exception):

    def __init__(self, message, errno=None):
        super().__init__(message)
        self.errno = errno


def _jsonable(value):
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return value


class ProcedureDAO:

    def call(self, name, args=()):
        conn = db.session.connection().connection
        cur = conn.cursor()
        result = None
        try:
            cur.callproc(name, tuple(args))
            while True:
                if cur.description and result is None:
                    cols = [d[0] for d in cur.description]
                    result = [{c: _jsonable(v) for c, v in zip(cols, row)} for row in cur.fetchall()]
                if not cur.nextset():
                    break
            db.session.commit()
        except pymysql.MySQLError as e:
            db.session.rollback()
            errno = e.args[0] if e.args and isinstance(e.args[0], int) else None
            message = e.args[1] if len(e.args) > 1 else str(e)
            raise ProcedureError(str(message), errno)
        finally:
            try:
                cur.close()
            except Exception:
                pass
        return result or []
