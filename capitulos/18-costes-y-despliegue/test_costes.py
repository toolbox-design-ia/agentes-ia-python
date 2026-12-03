from anthropic.types import Usage

from costes import DetectorRepeticion, RegistroUso, coste_llamada, resumen_por_dia

PRECIOS = {"m": {"entrada": 3.0, "salida": 15.0, "lectura_cache": 0.3, "escritura_cache": 3.75}}


def test_coste_con_cache():
    u = Usage(input_tokens=1_000, output_tokens=500, cache_read_input_tokens=10_000, cache_creation_input_tokens=0)
    assert abs(coste_llamada("m", u, PRECIOS) - (1_000 * 3 + 500 * 15 + 10_000 * 0.3) / 1e6) < 1e-12


def test_registro_y_tope(tmp_path):
    r = RegistroUso(tmp_path / "uso.jsonl", tope_usd=0.02)
    u = Usage(input_tokens=1_000, output_tokens=1_000)
    r.anotar("t", "m", u, PRECIOS)
    assert not r.superado()
    r.anotar("t", "m", u, PRECIOS)
    assert r.superado()
    assert list(resumen_por_dia(tmp_path / "uso.jsonl").values())[0] == 0.036


def test_detecta_repeticion():
    d = DetectorRepeticion(3)
    assert not d.repetida("buscar", {"q": "a"})
    assert not d.repetida("buscar", {"q": "a"})
    assert d.repetida("buscar", {"q": "a"})
    assert not d.repetida("buscar", {"q": "b"})
