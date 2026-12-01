"""Servidor Flask de la tiendita: interfaz web (páginas HTML) y API JSON."""

from urllib.parse import quote

from flask import Flask, jsonify, make_response, redirect, request

from tiendita import clientes, config, db, productos, usuarios, ventas, web


def create_app(ruta_db=None):
    app = Flask(__name__)
    con = db.conectar(ruta_db)
    db.crear_tablas(con)
    app.config["CON"] = con

    def usuario_actual():
        sesion = request.cookies.get("sesion", "")
        if ":" not in sesion:
            return None
        nombre, rol = sesion.split(":", 1)
        return {"usuario": nombre, "rol": rol}

    def ir(ruta, aviso=None):
        return redirect(ruta + (f"?aviso={quote(aviso)}" if aviso else ""), code=303)

    # ─── Páginas ───

    @app.get("/")
    def inicio():
        return web.pagina_productos(con, usuario_actual(), request.args.get("aviso"))

    @app.get("/vender")
    def vender():
        return web.pagina_vender(con, usuario_actual(), request.args.get("aviso"))

    @app.get("/clientes")
    def ver_clientes():
        return web.pagina_clientes(con, usuario_actual(), request.args.get("aviso"))

    @app.get("/corte")
    def corte():
        return web.pagina_corte(con, request.args.get("fecha"), usuario_actual(), request.args.get("aviso"))

    @app.get("/login")
    def login():
        return web.pagina_login(request.args.get("aviso"))

    @app.get("/salir")
    def salir():
        respuesta = ir("/login", "Sesión cerrada")
        respuesta.delete_cookie("sesion")
        return respuesta

    # ─── Formularios de la interfaz ───

    @app.post("/ui/login")
    def ui_login():
        f = request.form
        sesion = usuarios.iniciar_sesion(con, f.get("usuario"), f.get("clave"))
        if not sesion:
            return ir("/login", "Usuario o contraseña incorrectos")
        respuesta = ir("/", f"Hola, {sesion['usuario']}")
        respuesta.set_cookie("sesion", f"{sesion['usuario']}:{sesion['rol']}")
        return respuesta

    @app.post("/ui/productos")
    def ui_alta():
        f = request.form
        productos.crear_producto(con, f["nombre"], float(f["precio"]), f.get("categoria"), int(f.get("existencias", 0)), f.get("caducidad"))
        return ir("/", f"Se agregó {f['nombre']}")

    @app.post("/ui/productos/editar")
    def ui_editar():
        f = request.form
        productos.actualizar_producto(con, f["id"], precio=f["precio"], existencias=f["existencias"])
        return ir("/", "Cambios guardados")

    @app.post("/ui/productos/borrar")
    def ui_borrar():
        productos.eliminar_producto(con, request.form["id"])
        return ir("/", "Producto borrado")

    @app.post("/ui/vender")
    def ui_vender():
        f = request.form
        try:
            carrito = [(int(f["producto_id"]), int(f["cantidad"]))]
            venta = ventas.registrar_venta(con, carrito, f.get("cliente_id") or None, bool(f.get("a_credito")), f.get("cupon"))
        except (ValueError, KeyError) as error:
            return ir("/vender", f"No se pudo cobrar: {error}")
        total = con.execute("SELECT total FROM ventas WHERE id = ?", (venta,)).fetchone()["total"]
        return ir("/vender", f"Venta #{venta} por ${total:.2f}")

    @app.post("/ui/clientes")
    def ui_cliente():
        f = request.form
        clientes.crear_cliente(con, f["nombre"], f.get("telefono", ""))
        return ir("/clientes", f"Se agregó a {f['nombre']}")

    @app.post("/ui/abonar")
    def ui_abonar():
        clientes.abonar(con, request.form["id"], float(request.form["monto"]))
        return ir("/clientes", "Abono registrado")

    # ─── API JSON ───

    @app.get("/productos")
    def api_listar():
        return jsonify(productos.listar_productos(con))

    @app.get("/productos/<producto_id>")
    def api_obtener(producto_id):
        p = productos.obtener_producto(con, producto_id)
        return jsonify(p) if p else (jsonify({"error": "no existe"}), 404)

    @app.get("/buscar")
    def api_buscar():
        return jsonify(productos.buscar_productos(con, request.args.get("q", "")))

    @app.get("/corte/<fecha>")
    def api_corte(fecha):
        return jsonify(ventas.corte_de_caja(con, fecha))

    @app.post("/login")
    def api_login():
        datos = request.get_json(force=True)
        sesion = usuarios.iniciar_sesion(con, datos.get("usuario"), datos.get("clave"))
        return (jsonify(sesion), 200) if sesion else (jsonify({"error": "credenciales"}), 401)

    @app.post("/productos")
    def api_alta():
        d = request.get_json(force=True)
        nuevo = productos.crear_producto(con, d["nombre"], d["precio"], d.get("categoria", "abarrotes"), d.get("existencias", 0), d.get("caducidad"))
        return jsonify({"id": nuevo}), 201

    @app.post("/ventas")
    def api_venta():
        d = request.get_json(force=True)
        try:
            venta = ventas.registrar_venta(con, d["carrito"], d.get("cliente_id"), d.get("a_credito", False), d.get("cupon"))
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        return jsonify({"id": venta}), 201

    @app.put("/productos/<producto_id>")
    def api_editar(producto_id):
        productos.actualizar_producto(con, producto_id, **request.get_json(force=True))
        return jsonify({"ok": True})

    @app.delete("/productos/<producto_id>")
    def api_borrar(producto_id):
        productos.eliminar_producto(con, producto_id)
        return jsonify({"ok": True})

    @app.errorhandler(404)
    def no_existe(_error):
        return make_response(web.pagina("No existe", "<section><h2>Esa página no existe</h2></section>"), 404)

    return app


def main():
    print(f"Tiendita escuchando en http://127.0.0.1:{config.PORT}")
    create_app().run(host=config.HOST, port=config.PORT)


if __name__ == "__main__":
    main()
