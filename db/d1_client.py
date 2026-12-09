import copy
import math
import re
import threading
import time

import requests

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

CACHE_TTL = 60
_CACHEABLE = re.compile(r"\bfrom\s+\"?(tickets|nas_?backups|users)\"?(\s|$)", re.I)
_CACHE = {}
_LOCK = threading.Lock()
_LOCAL = threading.local()


def _post(url, headers, payload, timeout):
    s = getattr(_LOCAL, "session", None)
    if s is None:
        s = _LOCAL.session = requests.Session()
    return s.post(url, headers=headers, json=payload, timeout=timeout)


def _kind(sql):
    head = sql.lstrip()[:6].lower()
    if head == "select":
        return "cacheable" if _CACHEABLE.search(sql) else "read"
    if head == "pragma":
        return "read"
    return "write"


def _cache_get(key):
    with _LOCK:
        hit = _CACHE.get(key)
        if hit and time.time() - hit[0] < CACHE_TTL:
            return copy.deepcopy(hit[1])
        _CACHE.pop(key, None)
    return None


def _cache_put(key, value):
    with _LOCK:
        _CACHE[key] = (time.time(), copy.deepcopy(value))


def clear_cache():
    with _LOCK:
        _CACHE.clear()


def _ident(name):
    if not _IDENT.match(str(name)):
        raise ValueError(f"Invalid identifier: {name}")
    return f'"{name}"'


def _clean(v):
    if hasattr(v, "item"):
        v = v.item()
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, float) and math.isnan(v):
        return None
    if v is not None and v.__class__.__name__ in ("NAType", "NaTType"):
        return None
    return v


class D1Response:
    def __init__(self, data):
        self.data = data
        self.count = len(data)


class D1Client:
    def __init__(self, account_id, database_id, api_token, timeout=30):
        self.url = (
            f"https://api.cloudflare.com/client/v4/accounts/{account_id}"
            f"/d1/database/{database_id}/query"
        )
        self.headers = {"Authorization": f"Bearer {api_token}"}
        self.timeout = timeout
        self._cols = {}

    def query(self, sql, params=None):
        clean = [_clean(p) for p in (params or [])]
        kind = _kind(sql)
        key = ("query", sql, repr(clean))
        if kind == "cacheable":
            hit = _cache_get(key)
            if hit is not None:
                return hit
        r = _post(self.url, self.headers, {"sql": sql, "params": clean}, self.timeout)
        body = r.json()
        if not body.get("success"):
            raise RuntimeError(f"D1 error: {body.get('errors')}")
        rows = body["result"][0].get("results", [])
        if kind == "cacheable":
            _cache_put(key, rows)
        elif kind == "write":
            clear_cache()
        return rows

    def columns(self, table):
        if table not in self._cols:
            rows = self.query(f"PRAGMA table_info({_ident(table)})")
            self._cols[table] = {r["name"] for r in rows}
        return self._cols[table]

    def map_name(self, table, col):
        cols = self.columns(table)
        if col in cols:
            return col
        flat = col.replace("_", "").lower()
        return flat if flat in cols else col

    def map_cols(self, table, row):
        cols = self.columns(table)
        out = {}
        for k, v in row.items():
            m = self.map_name(table, k)
            if m not in cols:
                raise ValueError(f"Unknown column '{k}' for table '{table}'")
            out[m] = v
        return out

    def table(self, name):
        return D1Query(self, name)


READ_RENAMES = {
    "tickets": {
        "username": "user_name",
        "attendedby": "attended_by",
        "starttime": "start_time",
        "closetime": "close_time",
        "resolutiontime": "resolution_time",
    },
    "nasbackups": {
        "servername": "server_name",
        "storageused": "storage_used",
    },
}


class D1Query:
    def __init__(self, client, table):
        self.client, self.name, self.t = client, table, _ident(table)
        self.op, self.cols, self.payload = "select", "*", None
        self.where, self.params, self.lim = [], [], None

    def _resp(self, rows):
        ren = READ_RENAMES.get(self.name.replace("_", "").lower(), {})
        if ren:
            rows = [{ren.get(k, k): v for k, v in r.items()} for r in rows]
        return D1Response(rows)

    def select(self, cols="*", count=None):
        self.op = "select"
        self.cols = "*" if cols.strip() == "*" else ", ".join(
            _ident(self.client.map_name(self.name, c.strip())) for c in cols.split(",")
        )
        return self

    def insert(self, row):
        self.op, self.payload = "insert", self.client.map_cols(self.name, dict(row))
        return self

    def update(self, row):
        self.op, self.payload = "update", self.client.map_cols(self.name, dict(row))
        return self

    def delete(self):
        self.op = "delete"
        return self

    def eq(self, col, val):
        self.where.append(f"{_ident(self.client.map_name(self.name, col))} = ?")
        self.params.append(val)
        return self

    def ilike(self, col, val):
        op = "LIKE" if "%" in str(val) else "="
        self.where.append(f"lower({_ident(self.client.map_name(self.name, col))}) {op} lower(?)")
        self.params.append(val)
        return self

    def limit(self, n):
        self.lim = int(n)
        return self

    def execute(self):
        w = f" WHERE {' AND '.join(self.where)}" if self.where else ""
        if self.op == "select":
            sql = f"SELECT {self.cols} FROM {self.t}{w}"
            if self.lim:
                sql += f" LIMIT {self.lim}"
            return self._resp(self.client.query(sql, self.params))
        if self.op == "insert":
            keys = list(self.payload)
            sql = (f"INSERT INTO {self.t} ({', '.join(_ident(k) for k in keys)}) "
                   f"VALUES ({', '.join('?' for _ in keys)}) RETURNING *")
            return self._resp(self.client.query(sql, [self.payload[k] for k in keys]))
        if not w:
            raise ValueError("Refusing UPDATE/DELETE without a WHERE clause")
        if self.op == "update":
            sets = ", ".join(f"{_ident(k)} = ?" for k in self.payload)
            sql = f"UPDATE {self.t} SET {sets}{w} RETURNING *"
            return self._resp(self.client.query(sql, list(self.payload.values()) + self.params))
        sql = f"DELETE FROM {self.t}{w} RETURNING *"
        return self._resp(self.client.query(sql, self.params))
class D1Row:
    def __init__(self, cols, vals):
        self._cols, self._vals = list(cols), list(vals)

    def keys(self):
        return list(self._cols)

    def __getitem__(self, k):
        if isinstance(k, (int, slice)):
            return self._vals[k]
        try:
            return self._vals[self._cols.index(k)]
        except ValueError:
            raise IndexError(f"No item with that key: {k}")

    def get(self, k, default=None):
        try:
            return self[k]
        except IndexError:
            return default

    def __iter__(self):
        return iter(self._vals)

    def __len__(self):
        return len(self._vals)


class D1Cursor:
    def __init__(self, conn):
        self.conn = conn
        self._rows, self._pos = [], 0
        self.lastrowid, self.rowcount, self.description = None, -1, None

    def execute(self, sql, params=()):
        res = self.conn._run(sql, params)
        data = res.get("results") or {}
        cols = data.get("columns") or []
        self._rows = [D1Row(cols, r) for r in (data.get("rows") or [])]
        self._pos = 0
        meta = res.get("meta") or {}
        self.lastrowid = meta.get("last_row_id")
        self.rowcount = meta.get("changes", -1)
        self.description = [(c, None, None, None, None, None, None) for c in cols] if cols else None
        return self

    def executemany(self, sql, seq):
        for p in seq:
            self.execute(sql, p)
        return self

    def fetchone(self):
        if self._pos >= len(self._rows):
            return None
        row = self._rows[self._pos]
        self._pos += 1
        return row

    def fetchall(self):
        rows = self._rows[self._pos:]
        self._pos = len(self._rows)
        return rows

    def __iter__(self):
        return iter(self.fetchall())

    def close(self):
        pass


class D1Connection:
    row_factory = None

    def __init__(self, client):
        self.client = client
        self.raw_url = client.url.rsplit("/", 1)[0] + "/raw"

    def _run(self, sql, params=()):
        clean = [_clean(p) for p in (params or [])]
        kind = _kind(sql)
        key = ("raw", sql, repr(clean))
        if kind == "cacheable":
            hit = _cache_get(key)
            if hit is not None:
                return hit
        r = _post(self.raw_url, self.client.headers, {"sql": sql, "params": clean}, self.client.timeout)
        body = r.json()
        if not body.get("success"):
            raise RuntimeError(f"D1 error: {body.get('errors')}")
        res = body["result"][0]
        if kind == "cacheable":
            _cache_put(key, res)
        elif kind == "write":
            clear_cache()
        return res

    def cursor(self):
        return D1Cursor(self)

    def execute(self, sql, params=()):
        return self.cursor().execute(sql, params)

    def executemany(self, sql, seq):
        return self.cursor().executemany(sql, seq)

    def commit(self):
        pass

    def rollback(self):
        pass

    def close(self):
        pass
