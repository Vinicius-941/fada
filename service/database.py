import os
from contextlib import contextmanager
from getpass import getpass

import mysql.connector


@contextmanager
def session():
    user = os.environ.get("DB_USER") or input("Usuário MySQL: ").strip()
    if not user:
        raise ValueError("Informe um usuário do MySQL.")
    with mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=user,
        password=os.getenv("DB_PASSWORD") or getpass("Senha MySQL: "),
        database="fada",
        autocommit=False,
    ) as db, db.cursor() as cur:
        # O bloqueio é da conexão, portanto permanece entre commits.
        cur.execute("SELECT GET_LOCK('fada.risk.pipeline', 0)")
        if cur.fetchone()[0] != 1:
            raise RuntimeError("Já existe uma análise em execução ou o bloqueio falhou.")
        try:
            yield db, cur
        finally:
            db.rollback()
            cur.execute("SELECT RELEASE_LOCK('fada.risk.pipeline')")
            cur.fetchone()
