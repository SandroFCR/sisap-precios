import os
from datetime import date, datetime, timedelta
from pathlib import Path, PurePosixPath

from sisap.lake.bronze import LIMA, listar_pendientes, ruta_bronze

HOY = date(2026, 12, 8)


def test_ruta_bronze_modo_dia():
    resultado = ruta_bronze(PurePosixPath("2026-12-08/150000.html"), HOY)
    assert resultado == "sisap/modo=dia/fecha_ingesta=2026-12-08/2026-12-08/150000.html"


def test_ruta_bronze_modo_intervalo():
    resultado = ruta_bronze(PurePosixPath("intervalo/2026-12-01_2026-12-08/150000_x.html"), HOY)
    assert resultado == "sisap/modo=intervalo/fecha_ingesta=2026-12-08/2026-12-01_2026-12-08/150000_x.html"


def _crear_html(raiz: Path, relativa: str, dia: date) -> Path:
    """Crea un archivo falso y le pone la fecha de modificacion que queremos."""
    ruta = raiz / relativa
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("<html></html>", encoding="utf-8")
    momento = datetime(dia.year, dia.month, dia.day, 6, 0, tzinfo=LIMA).timestamp()
    os.utime(ruta, (momento, momento))
    return ruta


def test_listar_pendientes_solo_hoy(tmp_path):
    _crear_html(tmp_path, "intervalo/a_b/hoy.html", HOY)
    _crear_html(tmp_path, "2026-12-01/viejo.html", date(2026, 12, 1))

    resultado = listar_pendientes(tmp_path, ultimos_dias=1, hoy=HOY)

    assert [ruta.name for ruta, _ in resultado] == ["hoy.html"]


def test_listar_pendientes_incluye_ayer_con_2_dias(tmp_path):
    _crear_html(tmp_path, "intervalo/a_b/hoy.html", HOY)
    _crear_html(tmp_path, "mensual/2025_2026/ayer.html", date(2026, 12, 7))

    resultado = listar_pendientes(tmp_path, ultimos_dias=2, hoy=HOY)

    assert sorted(ruta.name for ruta, _ in resultado) == ["ayer.html", "hoy.html"]


def test_listar_pendientes_ignora_lo_que_no_es_html(tmp_path):
    _crear_html(tmp_path, "intervalo/a_b/notas.txt", HOY)

    assert listar_pendientes(tmp_path, ultimos_dias=1, hoy=HOY) == []


def test_listar_pendientes_usa_la_fecha_del_archivo_en_la_ruta(tmp_path):
    _crear_html(tmp_path, "mensual/2025_2026/ayer.html", date(2026, 12, 7))

    (_, destino), = listar_pendientes(tmp_path, ultimos_dias=2, hoy=HOY)

    assert "fecha_ingesta=2026-12-07" in destino


def test_listar_pendientes_excluye_ayer_con_1_dia(tmp_path):
    _crear_html(tmp_path, "intervalo/a_b/hoy.html", HOY)
    _crear_html(tmp_path, "mensual/2025_2026/ayer.html", HOY - timedelta(days=1))

    resultado = listar_pendientes(tmp_path, ultimos_dias=1, hoy=HOY)

    assert sorted(ruta.name for ruta, _ in resultado) == ["hoy.html"]