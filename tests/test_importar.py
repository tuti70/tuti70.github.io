import json

import pytest

from importar import PERFIL, adicionar, estreia, extrair_produtos, main, revisao_md

DESC = """Comprei o kit e testei tudo. Mais em https://www.testufo.com

Dá uma força pro Dudu lá: https://www.instagram.com/edu_de_melo/ (Fala que veio pelo otuti!)

 LINKS DE COMPRA:
 Braço de microfone FIFINE BM88: https://s.click.aliexpress.com/e/_DBujazP
 Site oficial da FIFINE: https://fifinemicrophone.com
 Lâmpada 30W: https:https://amzn.to/4aWEy6L
 🛒 Todos os produtos: https://tuti70.github.io/#kit
 Minha lista de produtos: https://www.mercadolivre.com.br/social/otuti/lists

 MEU PC:
 Fonte Corsair RM750
 https://meli.la/1EK4Unk
 Repetido: https://s.click.aliexpress.com/e/_DBujazP

 SAÍRAM DE LINHA (sem link):
 Monitor AOC HERO

_________
 Seja membro do canal:
https://www.youtube.com/channel/UCrlEoFms0QVAM_RB1rbHZbQ/join
 Depois do fim: https://amzn.to/naoentra
"""


def test_extrair_produtos():
    produtos, pulados = extrair_produtos(DESC)
    assert produtos == [
        {"nome": "Braço de microfone FIFINE BM88", "url": "https://s.click.aliexpress.com/e/_DBujazP",
         "loja": "AliExpress", "grupo": ""},
        {"nome": "Site oficial da FIFINE", "url": "https://fifinemicrophone.com", "loja": "Site oficial", "grupo": ""},
        {"nome": "Lâmpada 30W", "url": "https://amzn.to/4aWEy6L", "loja": "Amazon", "grupo": ""},
        {"nome": "Fonte Corsair RM750", "url": "https://meli.la/1EK4Unk", "loja": "Mercado Livre", "grupo": "MEU PC"},
    ]
    assert [p["url"] for p in pulados] == ["https://www.testufo.com", "https://www.instagram.com/edu_de_melo/"]


def test_nome_numa_linha_e_varios_links_embaixo():
    desc = "DDPAI Mola N3 Pro Dash Cam: \nhttps://s.click.aliexpress.com/e/_c43memZz\nhttps://mercadolivre.com/sec/2cHpMiT\n"
    produtos, _ = extrair_produtos(desc)
    assert [(p["nome"], p["loja"]) for p in produtos] == [
        ("DDPAI Mola N3 Pro Dash Cam", "AliExpress"), ("DDPAI Mola N3 Pro Dash Cam", "Mercado Livre")]


def test_limpa_enfeites_do_nome_e_do_grupo():
    desc = ("🛒 LINKS DE COMPRA RS:\n"
            "▪️ Filtro de Ar RS 1.6: https://meli.la/1uC6xj8\n"
            "⚙️ CÓDIGOS E PEÇAS:\n"
            "Luz de Cortesia (Original VW): 🔗 Link https://lista.mercadolivre.com.br/3b0947113\n"
            "Headset H13 (AliExpress): https://s.click.aliexpress.com/e/_onFHhn7\n"
            "PRODUTOS DO VÍDEO:\n"
            "Headset H13 (Mercado Livre): https://meli.la/2pcD1x7\n")
    produtos, _ = extrair_produtos(desc)
    assert [(p["nome"], p["grupo"]) for p in produtos] == [
        ("Filtro de Ar RS 1.6", "LINKS DE COMPRA RS"),
        ("Luz de Cortesia (Original VW)", "CÓDIGOS E PEÇAS"),
        ("Headset H13", "CÓDIGOS E PEÇAS"),
        ("Headset H13", ""),
    ]


def test_extrair_produtos_vazio():
    assert extrair_produtos("") == ([], [])
    assert extrair_produtos(None) == ([], [])


def yt(i, titulo, data, views=10, tipo="video", desc=" LINKS DE COMPRA:\n X: https://amzn.to/abc\n"):
    return {"id": i, "titulo": titulo, "url": "u", "data": data, "views": views, "tipo": tipo, "descricao": desc}


VIDEOS = [
    yt("aaaaaaaaaaa", "Lâmpada Elgin 30W", "2024-05-10"),
    yt("bbbbbbbbbbb", "Lâmpada Elgin 30W", "2025-01-01"),
    yt("ccccccccccc", "Short qualquer", "2025-02-01", tipo="short"),
    yt("ddddddddddd", "Sem nada", "2025-03-01", desc="só texto"),
]


def test_estreia():
    vitrine, sem, pulados = estreia(VIDEOS)
    assert vitrine["perfil"] == PERFIL
    assert [v["slug"] for v in vitrine["videos"]] == ["lampada-elgin-30w", "lampada-elgin-30w-2"]
    assert [v["youtube"] for v in vitrine["videos"]] == ["bbbbbbbbbbb", "aaaaaaaaaaa"]
    v = vitrine["videos"][0]
    assert v == {"slug": "lampada-elgin-30w", "youtube": "bbbbbbbbbbb", "titulo": "Lâmpada Elgin 30W",
                 "data": "2025-01-01", "views": 10, "destaque": False,
                 "produtos": [{"nome": "X", "url": "https://amzn.to/abc", "loja": "Amazon", "grupo": ""}]}
    assert [s["id"] for s in sem] == ["ddddddddddd"]
    assert pulados == {}


def test_adicionar_insere_por_data():
    vitrine, _, _ = estreia(VIDEOS)
    novo = adicionar(vitrine, yt("eeeeeeeeeee", "Novo", "2024-12-01"), "novo-video")
    assert novo["slug"] == "novo-video"
    assert [v["youtube"] for v in vitrine["videos"]] == ["bbbbbbbbbbb", "eeeeeeeeeee", "aaaaaaaaaaa"]


@pytest.mark.parametrize("video, slug", [
    (yt("eeeeeeeeeee", "Novo", "2024-12-01"), "lampada-elgin-30w"),
    (yt("aaaaaaaaaaa", "Novo", "2024-12-01"), "outro-slug"),
    (yt("eeeeeeeeeee", "Novo", "2024-12-01", desc="nada"), "outro-slug"),
    (yt("eeeeeeeeeee", "Novo", "2024-12-01"), "Slug Ruim"),
])
def test_adicionar_recusa(video, slug):
    vitrine, _, _ = estreia(VIDEOS)
    with pytest.raises(ValueError):
        adicionar(vitrine, video, slug)


def test_revisao_md_lista_tudo():
    vitrine, sem, _ = estreia(VIDEOS)
    md = revisao_md(vitrine, sem, {"lampada-elgin-30w": [{"url": "https://www.instagram.com/x", "linha": "Insta"}]})
    assert "2 vídeos" in md and "lampada-elgin-30w" in md and "https://amzn.to/abc" in md
    assert "Sem nada" in md and "https://www.instagram.com/x" in md


def test_main_estreia_nao_sobrescreve(tmp_path, monkeypatch):
    canal = tmp_path / "yt.json"
    canal.write_text(json.dumps({"videos": VIDEOS}), "utf-8")
    destino = tmp_path / "vitrine.json"
    monkeypatch.setattr("importar.VITRINE", destino)
    monkeypatch.setattr("importar.RAIZ", tmp_path)
    assert main(["--canal", str(canal)]) == 0
    assert len(json.loads(destino.read_text("utf-8"))["videos"]) == 2
    assert (tmp_path / "revisao-estreia.md").exists()
    assert main(["--canal", str(canal)]) == 1


def test_main_video_novo(tmp_path, monkeypatch):
    canal = tmp_path / "yt.json"
    canal.write_text(json.dumps({"videos": VIDEOS + [yt("eeeeeeeeeee", "Novo", "2026-12-01")]}), "utf-8")
    destino = tmp_path / "vitrine.json"
    vitrine, _, _ = estreia(VIDEOS)
    destino.write_text(json.dumps(vitrine), "utf-8")
    monkeypatch.setattr("importar.VITRINE", destino)
    assert main(["--canal", str(canal), "--video", "eeeeeeeeeee", "--slug", "novo"]) == 0
    assert json.loads(destino.read_text("utf-8"))["videos"][0]["slug"] == "novo"
    assert main(["--canal", str(canal), "--video", "zzzzzzzzzzz", "--slug", "x"]) == 1
