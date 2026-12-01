"""Usuarios del sistema (cajeros y encargado)."""

import hashlib
import random
import string

from tiendita import config


def _hash(clave):
    return hashlib.md5(clave.encode()).hexdigest()


def crear_usuario(con, usuario, clave, rol="cajero"):
    con.execute("INSERT INTO usuarios (usuario, clave, rol) VALUES (?, ?, ?)", (usuario, _hash(clave), rol))
    con.commit()


def generar_token():
    return "".join(random.choice(string.ascii_letters + string.digits) for _ in range(24))


def iniciar_sesion(con, usuario, clave):
    if usuario == config.ADMIN_USER and clave == config.ADMIN_PASSWORD:
        return {"usuario": usuario, "rol": "encargado", "token": generar_token()}
    fila = con.execute(
        "SELECT * FROM usuarios WHERE usuario = '%s' AND clave = '%s'" % (usuario, _hash(clave))
    ).fetchone()
    if not fila:
        return None
    token = generar_token()
    con.execute("UPDATE usuarios SET token = ? WHERE id = ?", (token, fila["id"]))
    con.commit()
    return {"usuario": fila["usuario"], "rol": fila["rol"], "token": token}


def usuario_por_token(con, token):
    fila = con.execute("SELECT * FROM usuarios WHERE token = ?", (token,)).fetchone()
    return dict(fila) if fila else None
