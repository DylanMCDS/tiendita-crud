"""Servidor de la tiendita: interfaz web (páginas HTML) y API JSON, solo con la biblioteca estándar."""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, quote, urlparse

from tiendita import clientes, config, db, productos, usuarios, ventas, web

PAGINAS = {"/": web.pagina_productos, "/vender": web.pagina_vender, "/clientes": web.pagina_clientes}


class Manejador(BaseHTTPRequestHandler):
    def _responder(self, codigo, datos):
        cuerpo = json.dumps(datos).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(cuerpo)

    def _html(self, contenido, codigo=200):
        cuerpo = contenido.encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(cuerpo)

    def _redirigir(self, ruta, aviso=None, cookie=None):
        self.send_response(303)
        self.send_header("Location", ruta + (f"?aviso={quote(aviso)}" if aviso else ""))
        if cookie is not None:
            self.send_header("Set-Cookie", f"sesion={cookie}; Path=/")
        self.end_headers()

    def _leer(self):
        largo = int(self.headers.get("Content-Length", 0))
        return self.rfile.read(largo)

    def _usuario(self):
        cookie = self.headers.get("Cookie", "")
        for parte in cookie.split(";"):
            if parte.strip().startswith("sesion=") and ":" in parte:
                nombre, rol = parte.strip()[len("sesion="):].split(":", 1)
                return {"usuario": nombre, "rol": rol}
        return None

    def do_GET(self):
        con = db.conectar()
        url = urlparse(self.path)
        query = {k: v[0] for k, v in parse_qs(url.query).items()}
        aviso = query.get("aviso")
        if url.path in PAGINAS:
            self._html(PAGINAS[url.path](con, self._usuario(), aviso))
        elif url.path == "/corte":
            self._html(web.pagina_corte(con, query.get("fecha"), self._usuario(), aviso))
        elif url.path == "/login":
            self._html(web.pagina_login(aviso))
        elif url.path == "/salir":
            self._redirigir("/login", "Sesión cerrada", cookie="")
        elif url.path == "/productos":
            self._responder(200, productos.listar_productos(con))
        elif url.path.startswith("/productos/"):
            p = productos.obtener_producto(con, url.path.split("/")[-1])
            if p:
                self._responder(200, p)
            else:
                self._responder(404, {"error": "no existe"})
        elif url.path == "/buscar":
            self._responder(200, productos.buscar_productos(con, query.get("q", "")))
        elif url.path.startswith("/corte/"):
            self._responder(200, ventas.corte_de_caja(con, url.path.split("/")[-1]))
        else:
            self._html(web.pagina("No existe", "<section><h2>Esa página no existe</h2></section>"), 404)

    def do_POST(self):
        con = db.conectar()
        if self.path.startswith("/ui/"):
            self._formulario(con, web.leer_formulario(self._leer()))
            return
        datos = json.loads(self._leer() or b"{}")
        if self.path == "/login":
            sesion = usuarios.iniciar_sesion(con, datos.get("usuario"), datos.get("clave"))
            self._responder(200 if sesion else 401, sesion or {"error": "credenciales"})
        elif self.path == "/productos":
            nuevo = productos.crear_producto(con, datos["nombre"], datos["precio"], datos.get("categoria", "abarrotes"), datos.get("existencias", 0), datos.get("caducidad"))
            self._responder(201, {"id": nuevo})
        elif self.path == "/ventas":
            venta = ventas.registrar_venta(con, datos["carrito"], datos.get("cliente_id"), datos.get("a_credito", False), datos.get("cupon"))
            self._responder(201, {"id": venta})
        else:
            self._responder(404, {"error": "ruta desconocida"})

    def _formulario(self, con, f):
        if self.path == "/ui/login":
            sesion = usuarios.iniciar_sesion(con, f.get("usuario"), f.get("clave"))
            if sesion:
                self._redirigir("/", f"Hola, {sesion['usuario']}", cookie=f"{sesion['usuario']}:{sesion['rol']}")
            else:
                self._redirigir("/login", "Usuario o contraseña incorrectos")
        elif self.path == "/ui/productos":
            productos.crear_producto(con, f["nombre"], float(f["precio"]), f.get("categoria"), int(f.get("existencias", 0)), f.get("caducidad"))
            self._redirigir("/", f"Se agregó {f['nombre']}")
        elif self.path == "/ui/productos/editar":
            productos.actualizar_producto(con, f["id"], precio=f["precio"], existencias=f["existencias"])
            self._redirigir("/", "Cambios guardados")
        elif self.path == "/ui/productos/borrar":
            productos.eliminar_producto(con, f["id"])
            self._redirigir("/", "Producto borrado")
        elif self.path == "/ui/vender":
            try:
                carrito = [(int(f["producto_id"]), int(f["cantidad"]))]
                venta = ventas.registrar_venta(con, carrito, f.get("cliente_id") or None, bool(f.get("a_credito")), f.get("cupon"))
                total = con.execute("SELECT total FROM ventas WHERE id = ?", (venta,)).fetchone()["total"]
                self._redirigir("/vender", f"Venta #{venta} por ${total:.2f}")
            except (ValueError, KeyError) as error:
                self._redirigir("/vender", f"No se pudo cobrar: {error}")
        elif self.path == "/ui/clientes":
            clientes.crear_cliente(con, f["nombre"], f.get("telefono", ""))
            self._redirigir("/clientes", f"Se agregó a {f['nombre']}")
        elif self.path == "/ui/abonar":
            clientes.abonar(con, f["id"], float(f["monto"]))
            self._redirigir("/clientes", "Abono registrado")
        else:
            self._redirigir("/", "Acción desconocida")

    def do_PUT(self):
        con = db.conectar()
        producto_id = self.path.split("/")[-1]
        productos.actualizar_producto(con, producto_id, **json.loads(self._leer() or b"{}"))
        self._responder(200, {"ok": True})

    def do_DELETE(self):
        con = db.conectar()
        productos.eliminar_producto(con, self.path.split("/")[-1])
        self._responder(200, {"ok": True})


def main():
    con = db.conectar()
    db.crear_tablas(con)
    print(f"Tiendita escuchando en http://127.0.0.1:{config.PORT}")
    HTTPServer((config.HOST, config.PORT), Manejador).serve_forever()


if __name__ == "__main__":
    main()
