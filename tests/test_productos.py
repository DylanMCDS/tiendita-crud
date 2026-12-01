from tiendita import productos


def test_crear_y_obtener(con):
    pid = productos.crear_producto(con, "Coca 600", 18.5, "refrescos", 24)
    p = productos.obtener_producto(con, pid)
    assert p["nombre"] == "Coca 600"
    assert p["existencias"] == 24


def test_listar(con):
    productos.crear_producto(con, "Bimbo", 45, "pan", 5)
    productos.crear_producto(con, "Leche Lala", 28, "lacteos", 10)
    assert len(productos.listar_productos(con)) == 2


def test_eliminar(con):
    pid = productos.crear_producto(con, "Sabritas", 20)
    productos.eliminar_producto(con, pid)
    assert productos.obtener_producto(con, pid) is None


def test_buscar(con):
    productos.crear_producto(con, "Coca 600", 18.5, "refrescos", 24)
    productos.crear_producto(con, "Coca 2L", 38, "refrescos", 0)
    con_existencia = productos.buscar_productos(con, "Coca", [lambda p: p["existencias"] > 0])
    assert [p["nombre"] for p in con_existencia] == ["Coca 600"]
