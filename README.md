# Tiendita de Don Chuy

CRUD básico de una tiendita de abarrotes en Python (solo biblioteca estándar + SQLite): productos, ventas,
fiado, usuarios y corte de caja, con una API HTTP mínima.

> Repositorio de práctica para el analizador **IA voy**. Tiene a propósito fallas de seguridad, pocas pruebas
> y código que no cumple todas las reglas de negocio de `docs/Requerimientos.md`. **No usar en producción.**

## Correr

```bash
python -m tiendita.servidor        # API en el puerto 8000
pip install -r requirements.txt
pytest
```

## Estructura

| Archivo | Qué hace |
|---|---|
| `tiendita/productos.py` | Alta, consulta, búsqueda, cambio y baja de productos |
| `tiendita/ventas.py` | Total con descuentos, registro de venta, fiado y corte de caja |
| `tiendita/usuarios.py` | Usuarios, inicio de sesión y tokens |
| `tiendita/respaldo.py` | Respaldo y restauración de la base |
| `tiendita/servidor.py` | API HTTP (`/productos`, `/ventas`, `/login`, `/corte/<fecha>`) |
| `docs/Requerimientos.md` | Reglas de negocio en lenguaje natural |
