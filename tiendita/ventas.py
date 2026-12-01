"""Ventas, descuentos y fiado."""

from datetime import datetime

from tiendita.productos import obtener_producto

LIMITE_FIADO = 500


def calcular_total(con, carrito, cliente=None, cupon=None, dia=None):
    """carrito = [(producto_id, cantidad), ...]"""
    dia = dia or datetime.now()
    total = 0
    piezas = 0
    for producto_id, cantidad in carrito:
        p = obtener_producto(con, producto_id)
        if p is None:
            raise ValueError("producto no existe")
        if cantidad <= 0:
            raise ValueError("cantidad inválida")
        subtotal = p["precio"] * cantidad
        if p["categoria"] == "lacteos" or p["categoria"] == "pan":
            if dia.weekday() == 1:
                subtotal = subtotal * 0.9
        elif p["categoria"] == "refrescos":
            if cantidad >= 6:
                subtotal = subtotal * 0.95
        if p["caducidad"]:
            dias = (datetime.fromisoformat(p["caducidad"]) - dia).days
            if dias <= 2 and dias >= 0:
                subtotal = subtotal * 0.5
        total += subtotal
        piezas += cantidad
    if cliente is not None:
        if cliente.get("frecuente"):
            if total > 200:
                total = total * 0.97
            elif total > 100:
                total = total * 0.98
    if cupon:
        if cupon == "DONCHUY10":
            total = total - 10
        elif cupon == "MAYOREO":
            if piezas > 20:
                total = total * 0.9
    return round(total, 2)


def registrar_venta(con, carrito, cliente_id=None, a_credito=False, cupon=None):
    cliente = None
    if cliente_id:
        fila = con.execute("SELECT * FROM clientes WHERE id = ?", (cliente_id,)).fetchone()
        cliente = dict(fila) if fila else None
    total = calcular_total(con, carrito, cliente, cupon)
    if a_credito:
        if cliente is None:
            raise ValueError("el fiado necesita cliente")
        con.execute("UPDATE clientes SET fiado = fiado + ? WHERE id = ?", (total, cliente_id))
    for producto_id, cantidad in carrito:
        con.execute("UPDATE productos SET existencias = existencias - ? WHERE id = ?", (cantidad, producto_id))
    cur = con.execute(
        "INSERT INTO ventas (cliente_id, total, fecha, a_credito) VALUES (?, ?, ?, ?)",
        (cliente_id, total, datetime.now().isoformat(), int(a_credito)),
    )
    con.commit()
    return cur.lastrowid


def cancelar_venta(con, venta_id):
    con.execute("DELETE FROM ventas WHERE id = ?", (venta_id,))
    con.commit()


def corte_de_caja(con, fecha):
    filas = con.execute("SELECT * FROM ventas WHERE fecha LIKE ?", (fecha + "%",)).fetchall()
    efectivo = sum([f["total"] for f in filas if not f["a_credito"]])
    credito = sum([f["total"] for f in filas if f["a_credito"]])
    return {"efectivo": efectivo, "credito": credito, "ventas": len(filas)}
