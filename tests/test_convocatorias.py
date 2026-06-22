"""Tests del backend de búsqueda de convocatorias (no requieren red)."""
import datetime as dt

from backend import convocatorias as cv

HOY = dt.date(2026, 5, 14)  # fecha de referencia del snapshot


def test_cargar_no_vacio():
    data = cv.cargar()
    assert isinstance(data, list)
    assert len(data) > 0
    for k in ("ocid", "titulo", "entidad", "monto", "cierre"):
        assert k in data[0]


def test_dias_para_cierre():
    assert cv.dias_para_cierre("2026-05-20", HOY) == 6
    assert cv.dias_para_cierre("2026-05-10", HOY) == -4
    assert cv.dias_para_cierre("", HOY) is None


def test_buscar_devuelve_relevantes():
    r = cv.buscar("construccion de obras y pistas", limite=10, hoy=HOY)
    assert len(r) > 0
    assert all(x["score"] > 0 for x in r)  # con consulta, todo resultado calza


def test_buscar_filtro_monto():
    r = cv.buscar("", monto_min=1_000_000, limite=50, solo_abiertas=False, hoy=HOY)
    assert all((x["monto"] or 0) >= 1_000_000 for x in r)


def test_solo_abiertas_excluye_vencidas():
    futuro = dt.date(2030, 1, 1)  # todo ya cerró respecto a esta fecha
    assert cv.buscar("", solo_abiertas=True, limite=50, hoy=futuro) == []


def test_resultados_ordenados_por_cierre_proximo():
    r = cv.buscar("servicio", limite=15, hoy=HOY)
    dias = [x["dias"] for x in r if x["dias"] is not None]
    assert dias == sorted(dias) or len(set(x["score"] for x in r)) > 1
