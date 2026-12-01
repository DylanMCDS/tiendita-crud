from tiendita import clientes, productos, web


def test_pagina_productos_lista_lo_que_hay(con):
    productos.crear_producto(con, "Coca 600", 18, "refrescos", 2)
    html = web.pagina_productos(con, aviso="Listo")
    assert "Coca 600" in html
    assert "Listo" in html
    assert 'class="bajo"' in html


def test_pagina_productos_vacia(con):
    assert "Todavía no hay productos" in web.pagina_productos(con)


def test_pagina_clientes_muestra_deuda(con):
    cid = clientes.crear_cliente(con, "Doña Toña", "5551234567")
    con.execute("UPDATE clientes SET fiado = 120 WHERE id = ?", (cid,))
    clientes.abonar(con, cid, 20)
    html = web.pagina_clientes(con, usuario={"usuario": "admin", "rol": "encargado"})
    assert "Doña Toña" in html
    assert "$100.00" in html
    assert "Salir" in html


def test_pagina_login():
    assert 'action="/ui/login"' in web.pagina_login()


def test_leer_formulario():
    assert web.leer_formulario(b"nombre=Pan+Bimbo&precio=45") == {"nombre": "Pan Bimbo", "precio": "45"}
