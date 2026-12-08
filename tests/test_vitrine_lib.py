import pytest

from vitrine_lib import gravar, ler, loja_de, sem_acento, slugificar


@pytest.mark.parametrize("url, loja", [
    ("https://meli.la/1FbHipG", "Mercado Livre"),
    ("https://mercadolivre.com/sec/2ASHWDL", "Mercado Livre"),
    ("https://lista.mercadolivre.com.br/oleo-5w30?matt_tool=1", "Mercado Livre"),
    ("https://amzn.to/4aWEy6L", "Amazon"),
    ("https://www.amazon.com.br/dp/B0X", "Amazon"),
    ("https://s.click.aliexpress.com/e/_DBujazP", "AliExpress"),
    ("https://fifinemicrophone.com", "Site oficial"),
    ("https://www.logitech.com/pt-br", "Site oficial"),
    ("https://www.meupositivo.com.br/x", "Site oficial"),
    ("https://www.leroymerlin.com.br/porta", "Leroy Merlin"),
    ("https://www.instagram.com/edu_de_melo/", None),
    ("https://www.youtube.com/@otutiJoga", None),
])
def test_loja_de(url, loja):
    assert loja_de(url) == loja


def test_sem_acento():
    assert sem_acento("Lâmpada Ação") == "Lampada Acao"


def test_slugificar_corta_e_tira_palavras_vazias():
    assert slugificar("Monitor OLED e tudo isso mesmo? SAMSUNG Odyssey") == "monitor-oled-tudo-mesmo"
    assert slugificar("Instalei luz de cortesia no Peugeot 208") == "instalei-luz-cortesia-peugeot"
    assert slugificar("???") == "video"


def test_ler_e_gravar(tmp_path):
    arq = tmp_path / "v.json"
    gravar({"a": "ção"}, arq)
    assert "ção" in arq.read_text("utf-8")
    assert ler(arq) == {"a": "ção"}
