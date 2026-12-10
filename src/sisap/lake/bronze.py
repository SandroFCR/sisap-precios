from datetime import date
from pathlib import PurePosixPath


def ruta_bronze(relativa: PurePosixPath, fecha_ingesta: date) -> str:
    partes = relativa.parts            # ej: ('intervalo', '2026-12-01_2026-12-08', '150000_x.html')
    primera = partes[0]             # HUECO 1: ¿qué posición es la primera?

    if primera in ("intervalo", "mensual"):
        modo = primera
        resto = partes[1:]           # HUECO 2: todo MENOS la primera
    else:
        modo = "dia"
        resto = partes               # HUECO 3: todas las partes

    lista = ["sisap", f"modo={modo}", f"fecha_ingesta={fecha_ingesta.isoformat()}"] + list(resto)
    return "/".join(lista)            # HUECO 4: ¿con qué texto unimos?