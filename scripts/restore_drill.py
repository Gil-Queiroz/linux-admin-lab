"""Exercise a SQLite restore using synthetic freight orders in a temporary directory."""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

ORDERS = [(101, 12500, "enviado"), (102, 8950, "pendente"), (103, 4300, "enviado")]


def inspect_db(db):
    if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
        raise ValueError("falha de integridade física")
    return db.execute("SELECT id, centavos, estado FROM pedidos ORDER BY id").fetchall()


def drill(scenario):
    with TemporaryDirectory(prefix="lab-") as folder:
        backup = Path(folder) / "backup.db"
        with closing(sqlite3.connect(":memory:")) as source:
            source.execute("""CREATE TABLE pedidos (
                id INTEGER PRIMARY KEY, centavos INTEGER NOT NULL, estado TEXT NOT NULL
            )""")
            source.executemany("INSERT INTO pedidos VALUES (?, ?, ?)", ORDERS)
            source.commit()
            expected = inspect_db(source)
            with closing(sqlite3.connect(backup)) as copy:
                source.backup(copy)
                if scenario == "divergente":
                    # Same count and total, but a pending item would disappear from the queue.
                    copy.execute("UPDATE pedidos SET estado='enviado' WHERE id=102")
                    copy.commit()

        if scenario == "truncado":
            backup.write_bytes(backup.read_bytes()[:128])

        with closing(sqlite3.connect(backup.as_uri() + "?mode=ro", uri=True)) as copy, \
                closing(sqlite3.connect(":memory:")) as restored:
            copy.backup(restored)
            actual = inspect_db(restored)
            if actual != expected:
                raise ValueError("integridade SQLite OK, mas os pedidos divergem da origem")
            return restored.execute("""SELECT COUNT(*), SUM(centavos),
                SUM(CASE WHEN estado='pendente' THEN 1 ELSE 0 END) FROM pedidos""").fetchone()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cenario", choices=["normal", "divergente", "truncado"], default="normal")
    try:
        count, cents, pending = drill(parser.parse_args().cenario)
    except (sqlite3.Error, ValueError, OSError) as exc:
        print(f"REPROVADO | {exc}")
        return 2
    print(f"APROVADO | pedidos={count} total_centavos={cents} pendentes={pending}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
