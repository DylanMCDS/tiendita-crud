"""Clientes y su cuenta de fiado."""


def crear_cliente(con, nombre, telefono=""):
    cur = con.execute("INSERT INTO clientes (nombre, telefono) VALUES (?, ?)", (nombre, telefono))
    con.commit()
    return cur.lastrowid


def listar_clientes(con):
    return [dict(r) for r in con.execute("SELECT * FROM clientes ORDER BY nombre").fetchall()]


def abonar(con, cliente_id, monto):
    con.execute("UPDATE clientes SET fiado = fiado - ? WHERE id = ?", (monto, cliente_id))
    con.commit()
