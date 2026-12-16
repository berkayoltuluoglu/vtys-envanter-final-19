"""Doğrudan, parametreli T-SQL erişimi. ORM kullanılmaz."""
import json
import os
from pathlib import Path
from decimal import Decimal
from datetime import datetime, date
import pymssql

DB_NAME = 'IhaMarmara_Envanter_Final19'

def settings():
    config = Path(os.environ.get('VTYS_DB_CONFIG', str(Path(__file__).with_name('db.local.json'))))
    if config.exists():
        return json.loads(config.read_text())
    return {'server': os.environ.get('VTYS_DB_HOST', '127.0.0.1'),
            'port': int(os.environ.get('VTYS_DB_PORT', '1433')),
            'user': os.environ.get('VTYS_DB_USER', 'sa'),
            'password': os.environ.get('VTYS_DB_PASSWORD', '')}

def connect(database=DB_NAME):
    return pymssql.connect(**settings(), database=database, charset='UTF-8',
                           autocommit=True, login_timeout=8, timeout=20)

def normalize(value):
    if isinstance(value, Decimal): return format(value, 'f')
    if isinstance(value, (datetime,date)): return value.isoformat()
    if isinstance(value, bytes): return value.hex()
    return value

def execute(sql, params=None, database=DB_NAME):
    with connect(database) as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            results=[]
            while True:
                if cur.description:
                    columns=[c[0] for c in cur.description]
                    rows=[[normalize(v) for v in row] for row in cur.fetchall()]
                    results.append({'columns': columns, 'rows': rows})
                if not cur.nextset(): break
            return results
