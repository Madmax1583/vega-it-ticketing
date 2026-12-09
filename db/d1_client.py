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

    def table(self, name):
        return D1Query(self, name)


class D1Query:
    def __init__(self, client, table):
        self.client, self.t = client, _ident(table)
        self.op, self.cols, self.payload = "select", "*", None
        self.where, self.params, self.lim = [], [], None

    def select(self, cols="*", count=None):
        self.op = "select"
        self.cols = "*" if cols.strip() == "*" else ", ".join(_ident(c.strip()) for c in cols.split(","))
        return self

    def insert(self, row):
        self.op, self.payload = "insert", dict(row)
        return self

    def update(self, row):
        self.op, self.payload = "update", dict(row)
        return self

    def delete(self):
        self.op = "delete"
        return self

    def eq(self, col, val):
        self.where.append(f"{_ident(col)} = ?")
        self.params.append(val)
        return self

    def ilike(self, col, val):
        op = "LIKE" if "%" in str(val) else "="
        self.where.append(f"lower({_ident(col)}) {op} lower(?)")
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
            return D1Response(self.client.query(sql, self.params))
        if self.op == "insert":
            keys = list(self.payload)
            sql = (f"INSERT INTO {self.t} ({', '.join(_ident(k) for k in keys)}) "
                   f"VALUES ({', '.join('?' for _ in keys)}) RETURNING *")
            return D1Response(self.client.query(sql, [self.payload[k] for k in keys]))
        if not w:
            raise ValueError("Refusing UPDATE/DELETE without a WHERE clause")
        if self.op == "update":
            sets = ", ".join(f"{_ident(k)} = ?" for k in self.payload)
            sql = f"UPDATE {self.t} SET {sets}{w} RETURNING *"
            return D1Response(self.client.query(sql, list(self.payload.values()) + self.params))
        sql = f"DELETE FROM {self.t}{w} RETURNING *"
        return D1Response(self.client.query(sql, self.params))