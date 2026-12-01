"""Configuración de la tiendita."""

import os

DB_PATH = os.environ.get("TIENDITA_DB", "tiendita.db")

# Datos del servidor
HOST = "0.0.0.0"
PORT = 8000

# Usuario administrador por defecto (lo usa Don Chuy para entrar)
ADMIN_USER = "admin"
ADMIN_PASSWORD = "tiendita123"

# Impuesto incluido en el precio de lista
IVA = 0.16
