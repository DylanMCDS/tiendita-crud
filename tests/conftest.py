import pytest

from tiendita import db


@pytest.fixture
def con():
    conexion = db.conectar(":memory:")
    db.crear_tablas(conexion)
    yield conexion
    conexion.close()
