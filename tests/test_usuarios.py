from tiendita import usuarios


def test_login_cajero(con):
    usuarios.crear_usuario(con, "lupita", "mostrador1")
    sesion = usuarios.iniciar_sesion(con, "lupita", "mostrador1")
    assert sesion["rol"] == "cajero"
    assert usuarios.usuario_por_token(con, sesion["token"])["usuario"] == "lupita"


def test_login_incorrecto(con):
    usuarios.crear_usuario(con, "lupita", "mostrador1")
    assert usuarios.iniciar_sesion(con, "lupita", "otra") is None
