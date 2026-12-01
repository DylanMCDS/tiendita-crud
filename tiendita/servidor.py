"""API HTTP mínima de la tiendita (solo biblioteca estándar)."""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from tiendita import config, db, productos, usuarios, ventas


class Manejador(BaseHTTPRequestHandler):
    def _responder(self, codigo, datos):
        cuerpo = json.dumps(datos).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(cuerpo)

    def _leer(self):
        largo = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(largo) or b"{}")

    def do_GET(self):
        con = db.conectar()
        if self.path == "/productos":
            self._responder(200, productos.listar_productos(con))
        elif self.path.startswith("/productos/"):
            p = productos.obtener_producto(con, self.path.split("/")[-1])
            if p:
                self._responder(200, p)
            else:
                self._responder(404, {"error": "no existe"})
        elif self.path.startswith("/buscar?q="):
            self._responder(200, productos.buscar_productos(con, self.path.split("=")[1]))
        elif self.path.startswith("/corte/"):
            self._responder(200, ventas.corte_de_caja(con, self.path.split("/")[-1]))
        else:
            self._responder(404, {"error": "ruta desconocida"})

    def do_POST(self):
        con = db.conectar()
        datos = self._leer()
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

    def do_PUT(self):
        con = db.conectar()
        producto_id = self.path.split("/")[-1]
        productos.actualizar_producto(con, producto_id, **self._leer())
        self._responder(200, {"ok": True})

    def do_DELETE(self):
        con = db.conectar()
        productos.eliminar_producto(con, self.path.split("/")[-1])
        self._responder(200, {"ok": True})


def main():
    con = db.conectar()
    db.crear_tablas(con)
    print(f"Tiendita escuchando en http://{config.HOST}:{config.PORT}")
    HTTPServer((config.HOST, config.PORT), Manejador).serve_forever()


if __name__ == "__main__":
    main()
