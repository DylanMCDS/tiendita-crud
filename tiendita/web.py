"""Interfaz web de la tiendita: páginas HTML armadas en Python, sin plantillas ni JavaScript."""

from datetime import date
from urllib.parse import parse_qs

from tiendita import clientes, productos, ventas

ESTILOS = """
body { font-family: system-ui, sans-serif; margin: 0; background: #faf7f2; color: #2b2622; }
header { background: #b5462b; color: #fff; padding: 14px 24px; display: flex; gap: 24px; align-items: center; }
header h1 { margin: 0; font-size: 20px; }
header nav a { color: #fff; margin-right: 16px; text-decoration: none; font-weight: 600; }
header .usuario { margin-left: auto; font-size: 14px; }
header .usuario a { color: #fff; }
main { max-width: 980px; margin: 24px auto; padding: 0 16px; }
section { background: #fff; border: 1px solid #e6ded3; border-radius: 10px; padding: 16px 20px; margin-bottom: 20px; }
h2 { margin-top: 0; font-size: 17px; }
table { width: 100%; border-collapse: collapse; font-size: 14px; }
th, td { text-align: left; padding: 7px 8px; border-bottom: 1px solid #eee5da; }
th { color: #7a6f66; font-weight: 600; }
td.num, th.num { text-align: right; }
form.linea { display: flex; flex-wrap: wrap; gap: 8px; align-items: end; }
form.celda { display: inline-flex; gap: 4px; margin: 0; }
label { display: flex; flex-direction: column; font-size: 12px; color: #7a6f66; gap: 2px; }
input, select { padding: 6px 8px; border: 1px solid #d6cbbd; border-radius: 6px; font-size: 14px; }
input.corto { width: 70px; }
button { background: #b5462b; color: #fff; border: 0; border-radius: 6px; padding: 7px 14px; font-size: 14px; cursor: pointer; }
button.secundario { background: #fff; color: #b5462b; border: 1px solid #b5462b; }
.aviso { background: #fff4d6; border: 1px solid #f0d58a; padding: 10px 14px; border-radius: 8px; margin-bottom: 16px; }
.bajo { color: #b5462b; font-weight: 600; }
.cifras { display: flex; gap: 16px; }
.cifra { flex: 1; background: #faf7f2; border-radius: 8px; padding: 12px; }
.cifra b { display: block; font-size: 22px; }
"""

MENU = [("/", "Productos"), ("/vender", "Vender"), ("/clientes", "Clientes"), ("/corte", "Corte de caja")]


def leer_formulario(cuerpo):
    datos = parse_qs(cuerpo.decode())
    return {k: v[0] for k, v in datos.items()}


def pagina(titulo, contenido, usuario=None, aviso=None):
    menu = "".join(f'<a href="{ruta}">{nombre}</a>' for ruta, nombre in MENU)
    if usuario:
        sesion = f'{usuario["usuario"]} ({usuario["rol"]}) · <a href="/salir">Salir</a>'
    else:
        sesion = '<a href="/login">Entrar</a>'
    caja_aviso = f'<div class="aviso">{aviso}</div>' if aviso else ""
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo} · Tiendita de Don Chuy</title><style>{ESTILOS}</style></head>
<body><header><h1>Tiendita de Don Chuy</h1><nav>{menu}</nav><span class="usuario">{sesion}</span></header>
<main>{caja_aviso}{contenido}</main></body></html>"""


def pagina_productos(con, usuario=None, aviso=None):
    filas = ""
    for p in productos.listar_productos(con):
        clase = ' class="bajo"' if p["existencias"] <= 3 else ""
        filas += f"""<tr><td>{p["id"]}</td><td>{p["nombre"]}</td><td>{p["categoria"]}</td>
<td class="num">${p["precio"]:.2f}</td><td class="num"{clase}>{p["existencias"]}</td><td>{p["caducidad"] or "—"}</td>
<td><form class="celda" method="post" action="/ui/productos/editar"><input type="hidden" name="id" value="{p["id"]}">
<input class="corto" name="precio" value="{p["precio"]}"><input class="corto" name="existencias" value="{p["existencias"]}">
<button class="secundario">Guardar</button></form></td>
<td><form class="celda" method="post" action="/ui/productos/borrar"><input type="hidden" name="id" value="{p["id"]}">
<button class="secundario">Borrar</button></form></td></tr>"""
    if not filas:
        filas = '<tr><td colspan="8">Todavía no hay productos. Da de alta el primero abajo.</td></tr>'
    contenido = f"""<section><h2>Productos</h2><table>
<tr><th>#</th><th>Nombre</th><th>Categoría</th><th class="num">Precio</th><th class="num">Existencias</th><th>Caduca</th><th>Precio / existencias</th><th></th></tr>
{filas}</table></section>
<section><h2>Dar de alta</h2><form class="linea" method="post" action="/ui/productos">
<label>Nombre<input name="nombre" required></label>
<label>Categoría<select name="categoria">
<option>abarrotes</option><option>lacteos</option><option>pan</option><option>refrescos</option><option>botanas</option><option>limpieza</option>
</select></label>
<label>Precio<input class="corto" name="precio" required></label>
<label>Existencias<input class="corto" name="existencias" value="0"></label>
<label>Caduca<input type="date" name="caducidad"></label>
<button>Agregar</button></form></section>"""
    return pagina("Productos", contenido, usuario, aviso)


def pagina_vender(con, usuario=None, aviso=None):
    opciones = "".join(
        f'<option value="{p["id"]}">{p["nombre"]} · ${p["precio"]:.2f} ({p["existencias"]} pzs)</option>'
        for p in productos.listar_productos(con)
    )
    opciones_clientes = '<option value="">Mostrador (sin cliente)</option>' + "".join(
        f'<option value="{c["id"]}">{c["nombre"]}</option>' for c in clientes.listar_clientes(con)
    )
    contenido = f"""<section><h2>Nueva venta</h2><form class="linea" method="post" action="/ui/vender">
<label>Producto<select name="producto_id">{opciones}</select></label>
<label>Cantidad<input class="corto" name="cantidad" value="1"></label>
<label>Cliente<select name="cliente_id">{opciones_clientes}</select></label>
<label>Cupón<input class="corto" name="cupon"></label>
<label>Fiado<input type="checkbox" name="a_credito" value="1"></label>
<button>Cobrar</button></form></section>"""
    return pagina("Vender", contenido, usuario, aviso)


def pagina_clientes(con, usuario=None, aviso=None):
    filas = "".join(
        f"""<tr><td>{c["nombre"]}</td><td>{c["telefono"] or "—"}</td><td class="num">${c["fiado"]:.2f}</td>
<td><form class="celda" method="post" action="/ui/abonar"><input type="hidden" name="id" value="{c["id"]}">
<input class="corto" name="monto" placeholder="$"><button class="secundario">Abonar</button></form></td></tr>"""
        for c in clientes.listar_clientes(con)
    ) or '<tr><td colspan="4">Sin clientes todavía.</td></tr>'
    contenido = f"""<section><h2>Clientes y fiado</h2><table>
<tr><th>Nombre</th><th>Teléfono</th><th class="num">Debe</th><th></th></tr>{filas}</table></section>
<section><h2>Nuevo cliente</h2><form class="linea" method="post" action="/ui/clientes">
<label>Nombre<input name="nombre" required></label><label>Teléfono<input name="telefono"></label>
<button>Agregar</button></form></section>"""
    return pagina("Clientes", contenido, usuario, aviso)


def pagina_corte(con, fecha=None, usuario=None, aviso=None):
    fecha = fecha or date.today().isoformat()
    corte = ventas.corte_de_caja(con, fecha)
    contenido = f"""<section><h2>Corte de caja</h2>
<form class="linea" method="get" action="/corte"><label>Día<input type="date" name="fecha" value="{fecha}"></label>
<button class="secundario">Ver</button></form><br>
<div class="cifras"><div class="cifra">Contado<b>${corte["efectivo"]:.2f}</b></div>
<div class="cifra">Fiado<b>${corte["credito"]:.2f}</b></div><div class="cifra">Ventas<b>{corte["ventas"]}</b></div></div>
</section>"""
    return pagina("Corte de caja", contenido, usuario, aviso)


def pagina_login(aviso=None):
    contenido = """<section><h2>Entrar</h2><form class="linea" method="post" action="/ui/login">
<label>Usuario<input name="usuario" required></label><label>Contraseña<input type="password" name="clave" required></label>
<button>Entrar</button></form></section>"""
    return pagina("Entrar", contenido, None, aviso)
