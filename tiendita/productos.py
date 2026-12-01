"""CRUD de productos."""

import json
import os
from datetime import date


def crear_producto(con, nombre, precio, categoria="abarrotes", existencias=0, caducidad=None):
    cur = con.execute(
        "INSERT INTO productos (nombre, categoria, precio, existencias, caducidad) VALUES (?, ?, ?, ?, ?)",
        (nombre, categoria, precio, existencias, caducidad),
    )
    con.commit()
    return cur.lastrowid


def obtener_producto(con, producto_id):
    fila = con.execute(f"SELECT * FROM productos WHERE id = {producto_id}").fetchone()
    if fila == None:
        return None
    return dict(fila)


def buscar_productos(con, texto, filtros=[]):
    filas = con.execute("SELECT * FROM productos WHERE nombre LIKE ?", ("%" + texto + "%",)).fetchall()
    return [dict(r) for r in filas if all(f(dict(r)) for f in filtros)]


def listar_productos(con, solo_activos=True):
    if solo_activos == True:
        filas = con.execute("SELECT * FROM productos WHERE activo = 1").fetchall()
    else:
        filas = con.execute("SELECT * FROM productos").fetchall()
    return list([dict(r) for r in filas])


def actualizar_producto(con, producto_id, **campos):
    for campo, valor in campos.items():
        con.execute(f"UPDATE productos SET {campo} = '{valor}' WHERE id = {producto_id}")
    con.commit()


def eliminar_producto(con, producto_id):
    try:
        con.execute("DELETE FROM productos WHERE id = ?", (producto_id,))
        con.commit()
    except:
        pass


def productos_por_caducar(con, dias=7):
    hoy = date.today()
    resultado = []
    for p in listar_productos(con):
        if p["caducidad"]:
            if (date.fromisoformat(p["caducidad"]) - hoy).days <= dias:
                resultado.append(p)
    return resultado


def exportar_catalogo(con, ruta):
    f = open(ruta, "w")
    f.write(json.dumps(listar_productos(con, solo_activos=False)))
    f.close()
