"""Confere o vitrine.json antes de publicar.

Uso: python ferramentas/checar.py [caminho]
Sai com código 1 se achar qualquer problema.
"""
import json
import re
import sys

from vitrine_lib import LOJAS, RE_SLUG, VITRINE, ler, sem_acento

PROIBIDOS = ("pegouoesquema", "pegou o esquema")
RE_YOUTUBE = re.compile(r"[\w-]{11}")
RE_DATA = re.compile(r"\d{4}-\d{2}-\d{2}")


def erros(vitrine):
    achados = []
    texto = sem_acento(json.dumps(vitrine, ensure_ascii=False)).lower()
    achados += [f"menção proibida: {p}" for p in PROIBIDOS if p in texto]

    perfil = vitrine.get("perfil") or {}
    if not perfil.get("nome"):
        achados.append("perfil sem nome")
    for b in perfil.get("botoes", []):
        if not str(b.get("url", "")).startswith("https://"):
            achados.append(f"botão '{b.get('rotulo')}' sem link https://")
    for l in perfil.get("lojas", []):
        if l.get("loja") not in LOJAS:
            achados.append(f"loja desconhecida no topo: {l.get('loja')}")
        # sem url = o bloco filtra a página por essa loja (ex.: AliExpress, que não tem loja de afiliado)
        if "url" in l and not str(l["url"]).startswith("https://"):
            achados.append(f"loja '{l.get('loja')}' sem link https://")

    videos = vitrine.get("videos")
    if not isinstance(videos, list) or not videos:
        achados.append("nenhum vídeo")
        return achados

    slugs, ids = set(), set()
    for i, v in enumerate(videos, 1):
        slug = v.get("slug", "")
        nome = slug or f"vídeo {i}"
        if not RE_SLUG.fullmatch(slug):
            achados.append(f"{nome}: slug fora do padrão (minúsculo, sem acento, com hífen)")
        elif slug in slugs:
            achados.append(f"{nome}: slug repetido")
        slugs.add(slug)
        yt = v.get("youtube", "")
        if not RE_YOUTUBE.fullmatch(yt):
            achados.append(f"{nome}: id do YouTube inválido")
        elif yt in ids:
            achados.append(f"{nome}: vídeo do YouTube repetido")
        ids.add(yt)
        if not v.get("titulo"):
            achados.append(f"{nome}: sem título")
        if not RE_DATA.fullmatch(str(v.get("data", ""))):
            achados.append(f"{nome}: data fora do padrão AAAA-MM-DD")
        if not isinstance(v.get("views"), int):
            achados.append(f"{nome}: views precisa ser número")
        produtos = v.get("produtos") or []
        if not produtos:
            achados.append(f"{nome}: sem produtos")
        for p in produtos:
            if not p.get("nome"):
                achados.append(f"{nome}: produto sem nome")
            url = str(p.get("url", ""))
            if not url.startswith("https://"):
                achados.append(f"{nome}: '{p.get('nome')}' sem link https://")
            if p.get("loja") not in LOJAS:
                achados.append(f"{nome}: '{p.get('nome')}' com loja desconhecida ({p.get('loja')})")
            if "internacional" in url.lower():
                achados.append(f"{nome}: '{p.get('nome')}' é anúncio internacional do ML")
    return achados


def main(caminho=VITRINE):
    getattr(sys.stdout, "reconfigure", lambda **_: None)(encoding="utf-8")
    try:
        vitrine = ler(caminho)
    except (OSError, json.JSONDecodeError) as e:
        print(f"❌ não consegui ler {caminho}: {e}")
        return 1
    lista = erros(vitrine)
    for e in lista:
        print("❌", e)
    if not lista:
        print(f"✅ vitrine ok: {len(vitrine['videos'])} vídeos")
    return 1 if lista else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
