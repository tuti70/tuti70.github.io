"""Atualiza as views com os dados do Painel e marca os mais vistos.

Uso: python ferramentas/destaques.py
"""
import argparse
import json
import sys

from vitrine_lib import CANAL_YT, VITRINE, gravar, ler


def aplicar(vitrine, videos_yt, n=6):
    views = {v["id"]: v["views"] for v in videos_yt}
    for v in vitrine["videos"]:
        if v["youtube"] in views:
            v["views"] = int(views[v["youtube"]])
    top = sorted(vitrine["videos"], key=lambda v: v["views"], reverse=True)[:n]
    escolhidos = {v["slug"] for v in top}
    for v in vitrine["videos"]:
        v["destaque"] = v["slug"] in escolhidos
    return [v["slug"] for v in top]


def main(argv=None):
    getattr(sys.stdout, "reconfigure", lambda **_: None)(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--canal", default=str(CANAL_YT))
    a = ap.parse_args(argv)
    videos_yt = json.loads(open(a.canal, encoding="utf-8").read())["videos"]
    vitrine = ler(VITRINE)
    top = aplicar(vitrine, videos_yt)
    gravar(vitrine, VITRINE)
    print("🔥 Mais vistos:", ", ".join(top))
    return 0


if __name__ == "__main__":
    sys.exit(main())
