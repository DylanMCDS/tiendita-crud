# Tiendita de Don Chuy

CRUD básico de una tiendita de abarrotes en Python con Flask y SQLite: productos, ventas,
fiado, clientes, usuarios y corte de caja. Tiene interfaz web (páginas HTML armadas en Python, sin JavaScript)
y una API JSON. `tiendita.servidor.create_app()` arma la app (sirve para las pruebas con `app.test_client()`).

> Repositorio de práctica para el analizador **IA voy**. Tiene a propósito fallas de seguridad, pocas pruebas
> y código que no cumple todas las reglas de negocio de `docs/Requerimientos.md`. **No usar en producción.**

## Correr

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m tiendita.servidor        # abre http://127.0.0.1:8000 (usuario admin / tiendita123)
pytest
```

## Estructura

| Archivo | Qué hace |
|---|---|
| `tiendita/productos.py` | Alta, consulta, búsqueda, cambio y baja de productos |
| `tiendita/ventas.py` | Total con descuentos, registro de venta, fiado y corte de caja |
| `tiendita/usuarios.py` | Usuarios, inicio de sesión y tokens |
| `tiendita/respaldo.py` | Respaldo y restauración de la base |
| `tiendita/clientes.py` | Clientes, deuda de fiado y abonos |
| `tiendita/web.py` | Páginas de la interfaz: Productos, Vender, Clientes, Corte de caja y Entrar |
| `tiendita/servidor.py` | App Flask (`create_app`): rutas de la interfaz (`/`, `/vender`, `/clientes`, `/corte`, `/login`) y API JSON (`/productos`, `/ventas`, `/buscar`, `/corte/<fecha>`) |
| `docs/Requerimientos.md` | Reglas de negocio en lenguaje natural |
