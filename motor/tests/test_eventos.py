from datetime import date

from rudasys.eventos import FED, FERIADOS, avisos, da_semana, proximo_pregao
from rudasys.noticias import classificar, fala_da_empresa

txt = lambda d: " | ".join(a["texto"] for a in avisos(d))


def test_vespera_de_payroll_cpi_e_fed():
    assert "payroll sex 08/01, 10h30 (regra do Rudá)" in txt(date(2027, 1, 7))
    assert "CPI" in txt(date(2027, 1, 12)) and "CPI" not in txt(date(2027, 1, 13))
    assert "Fed decide juros qua 27/01, 16h" in txt(date(2027, 1, 26)) and "dia de Fed" in txt(date(2027, 1, 27))
    assert "15h" in txt(date(2027, 3, 17))  # horário de verão de NY
    assert avisos(date(2027, 1, 20)) == []


def test_feriado_prolongado_e_fim_do_calendario():
    assert proximo_pregao(date(2026, 12, 24)) == date(2026, 12, 28)
    assert "só volta seg 28/12" in txt(date(2026, 12, 24)) and "Meio pregão" in txt(date(2026, 12, 24))
    assert "vencido" in txt(date(2028, 1, 3))
    assert all(d.weekday() < 5 for d in FERIADOS) and all(d.weekday() == 2 for d in FED)
    assert "qui 24/12: meio pregão" in da_semana(date(2026, 12, 21))[0]["texto"]


def test_noticia_so_da_propria_empresa():
    assert classificar("Verisign downgraded to Neutral at Citi") == "rebaixamento"
    assert classificar("Akamai shares climb on AI demand") is None
    assert fala_da_empresa("Verisign downgraded", "VRSN", "VeriSign, Inc.")
    assert not fala_da_empresa("Netflix to acquire Warner", "T", "AT&T Inc.")
