from datetime import date
from pathlib import PurePosixPath

from sisap.lake.bronze import ruta_bronze

HOY = date(2026, 12, 8)


def test_ruta_bronze_modo_dia():
    resultado = ruta_bronze(PurePosixPath("2026-12-08/150000.html"), HOY)
    assert resultado == "sisap/modo=dia/fecha_ingesta=2026-12-08/2026-12-08/150000.html"


def test_ruta_bronze_modo_intervalo():
    resultado = ruta_bronze(PurePosixPath("intervalo/2026-12-01_2026-12-08/150000_x.html"), HOY)
    assert resultado == "sisap/modo=intervalo/fecha_ingesta=2026-12-08/2026-12-01_2026-12-08/150000_x.html"   # HUECO: ¿qué debería devolver?