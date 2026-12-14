import copy
import json

import pytest

from checar import erros, main

BOA = {
    "perfil": {"nome": "Otuti", "frase": "Carro, setup e tecnologia", "foto": "foto.jpg",
               "botoes": [{"rotulo": "YouTube", "url": "https://www.youtube.com/@otuti"}]},
    "videos": [{
        "slug": "lampada-elgin", "youtube": "PXVTfSVLZkQ", "titulo": "Lâmpada Elgin 30W",
        "data": "2024-05-10", "views": 10, "destaque": False,
        "produtos": [{"nome": "Lâmpada 30W", "url": "https://amzn.to/4aWEy6L", "loja": "Amazon", "grupo": ""}],
    }],
}


def com(mudar):
    v = copy.deepcopy(BOA)
    mudar(v)
    return v


def test_vitrine_boa_passa():
    assert erros(BOA) == []


@pytest.mark.parametrize("mudar, trecho", [
    (lambda v: v["videos"][0].update(slug="Lâmpada Elgin"), "slug fora do padrão"),
    (lambda v: v["videos"].append(copy.deepcopy(v["videos"][0])), "slug repetido"),
    (lambda v: v["videos"][0].update(youtube="abc"), "id do YouTube"),
    (lambda v: v["videos"][0].update(titulo=""), "sem título"),
    (lambda v: v["videos"][0].update(data="10/05/2024"), "data"),
    (lambda v: v["videos"][0].update(views="10"), "views"),
    (lambda v: v["videos"][0].update(produtos=[]), "sem produtos"),
    (lambda v: v["videos"][0]["produtos"][0].update(nome=""), "produto sem nome"),
    (lambda v: v["videos"][0]["produtos"][0].update(url="http://amzn.to/x"), "sem link https://"),
    (lambda v: v["videos"][0]["produtos"][0].update(loja="Shopee"), "loja desconhecida"),
    (lambda v: v["videos"][0]["produtos"][0].update(url="https://www.mercadolivre.com.br/internacional/x"), "internacional"),
    (lambda v: v["videos"][0].update(titulo="Veja o Pegou o Esquema"), "proibida"),
    (lambda v: v["perfil"]["botoes"].append({"rotulo": "X", "url": "https://youtube.com/@PegouOEsquema"}), "proibida"),
    (lambda v: v["perfil"]["botoes"].append({"rotulo": "X", "url": "www.x.com"}), "botão"),
    (lambda v: v["perfil"].update(lojas=[{"loja": "Amazon", "url": "amazon.com.br/shop/x"}]), "loja 'Amazon' sem link"),
    (lambda v: v["perfil"].update(lojas=[{"loja": "Shopee", "url": "https://shopee.com.br"}]), "loja desconhecida no topo"),
    (lambda v: v.update(videos=[]), "nenhum vídeo"),
])
def test_erros_acha_cada_problema(mudar, trecho):
    achados = erros(com(mudar))
    assert any(trecho in e for e in achados), achados


def test_main_ok(tmp_path):
    arq = tmp_path / "vitrine.json"
    arq.write_text(json.dumps(BOA), "utf-8")
    assert main(arq) == 0


def test_main_json_quebrado(tmp_path):
    arq = tmp_path / "vitrine.json"
    arq.write_text("{", "utf-8")
    assert main(arq) == 1
