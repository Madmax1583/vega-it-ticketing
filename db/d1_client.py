import math
import re
import requests

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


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
        r = requests.post(
            self.url,
            headers=self.headers,
            json={"sql": sql, "params": [_clean(p) for p in (params or [])]},
            timeout=self.timeout,
        )
        body = r.json()
        if not body.get("success"):
            raise RuntimeError(f"D1 error: {body.get('errors')}")
        return body["result"][0].get("results", [])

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