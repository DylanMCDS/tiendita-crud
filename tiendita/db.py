"""Conexión a SQLite y creación de tablas."""

import sqlite3

from tiendita import config


def conectar(ruta=None):
    # Una sola conexión la comparten los hilos de Flask
    con = sqlite3.connect(ruta or config.DB_PATH, check_same_thread=False)
    con.row_factory = sqlite3.Row
    return con


def crear_tablas(con):
    con.executescript(
        """
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria TEXT,
            precio REAL NOT NULL,
            existencias INTEGER NOT NULL DEFAULT 0,
            caducidad TEXT,
            activo INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT,
            fiado REAL NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER,
            total REAL NOT NULL,
            fecha TEXT NOT NULL,
            a_credito INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            clave TEXT NOT NULL,
            rol TEXT NOT NULL DEFAULT 'cajero',
            token TEXT
        );
        """
    )
    con.commit()
