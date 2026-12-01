from datetime import datetime

from tiendita import productos, ventas

MARTES = datetime(2026, 12, 1, 10, 0)


def test_total_simple(con):
    pid = productos.crear_producto(con, "Sabritas", 20, "botanas", 10)
    assert ventas.calcular_total(con, [(pid, 2)], dia=MARTES) == 40


def test_no_se_vende_mas_de_lo_que_hay(con):
    # Regla 3.1 del documento: no se puede vender más de lo que hay en el anaquel
    pid = productos.crear_producto(con, "Leche Lala", 28, "lacteos", 1)
    venta = ventas.registrar_venta(con, [(pid, 3)])
    assert venta is None


def test_martes_de_lacteos(con):
    pid = productos.crear_producto(con, "Leche Lala", 30, "lacteos", 10)
    assert ventas.calcular_total(con, [(pid, 1)], dia=MARTES) == 27


def test_corte_de_caja(con):
    pid = productos.crear_producto(con, "Sabritas", 20, "botanas", 10)
    ventas.registrar_venta(con, [(pid, 1)])
    hoy = datetime.now().date().isoformat()
    assert ventas.corte_de_caja(con, hoy)["ventas"] == 1
