import json

from destaques import aplicar, main


def vit(*views):
    return {"perfil": {}, "videos": [
        {"slug": f"v{i}", "youtube": f"id{i}", "views": v, "destaque": True} for i, v in enumerate(views)]}


def test_aplicar_atualiza_views_e_marca_top():
    vitrine = vit(10, 20, 30, 40)
    top = aplicar(vitrine, [{"id": "id0", "views": 500}, {"id": "id9", "views": 9999}], n=2)
    assert top == ["v0", "v3"]
    assert [v["views"] for v in vitrine["videos"]] == [500, 20, 30, 40]
    assert [v["destaque"] for v in vitrine["videos"]] == [True, False, False, True]


def test_aplicar_com_menos_videos_que_n():
    vitrine = vit(1, 2)
    assert aplicar(vitrine, [], n=6) == ["v1", "v0"]
    assert all(v["destaque"] for v in vitrine["videos"])


def test_main(tmp_path, monkeypatch):
    canal = tmp_path / "yt.json"
    canal.write_text(json.dumps({"videos": [{"id": "id1", "views": 7}]}), "utf-8")
    destino = tmp_path / "vitrine.json"
    destino.write_text(json.dumps(vit(1, 2)), "utf-8")
    monkeypatch.setattr("destaques.VITRINE", destino)
    assert main(["--canal", str(canal)]) == 0
    assert json.loads(destino.read_text("utf-8"))["videos"][1]["views"] == 7
