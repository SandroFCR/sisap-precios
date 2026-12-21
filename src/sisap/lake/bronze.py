from datetime import date, datetime, timedelta, timezone
from pathlib import Path, PurePosixPath

# Peru es UTC-5 todo el anio (sin horario de verano)
LIMA = timezone(timedelta(hours=-5))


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

def fecha_de_archivo(ruta: Path) -> date:
    """Dia (hora Peru) en que se escribio el archivo."""
    segundos = ruta.stat().st_mtime
    return datetime.fromtimestamp(segundos, tz=LIMA).date()


def listar_pendientes(raiz: Path, ultimos_dias: int, hoy: date) -> list[tuple[Path, str]]:
    """(archivo_local, ruta_en_bronze) de los .html escritos en los ultimos N dias."""
    desde = hoy - timedelta(days=ultimos_dias)          # HUECO 1
    pendientes = []
    for ruta in sorted(raiz.rglob("*.html")):      # HUECO 2
        fecha = fecha_de_archivo(ruta)
        if fecha <= desde:                     # HUECO 3
            continue
        relativa = PurePosixPath(ruta.relative_to(raiz).as_posix())
        pendientes.append((ruta, ruta_bronze(relativa, fecha)))
    return pendientes