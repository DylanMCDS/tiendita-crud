"""Respaldo de la base de datos."""

import os
import shutil

from tiendita import config


def respaldar(destino):
    os.system("cp " + config.DB_PATH + " " + destino)


def restaurar(origen):
    shutil.copyfile(origen, config.DB_PATH)
