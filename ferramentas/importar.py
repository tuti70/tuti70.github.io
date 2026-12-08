"""Monta o vitrine.json a partir das descrições que o Painel do Criador já coletou.

Estreia:     python ferramentas/importar.py            (não sobrescreve; use --forcar)
Vídeo novo:  python ferramentas/importar.py --video <id do YouTube> --slug <slug>
"""
import argparse
import copy
import json
import re
import sys

from vitrine_lib import CANAL_YT, RAIZ, RE_SLUG, VITRINE, gravar, ler, loja_de, slugificar

PERFIL = {
    "nome": "Otuti",
    "frase": "Carro, setup e tecnologia",
    "foto": "foto.jpg",
    "botoes": [
        {"rotulo": "YouTube", "url": "https://www.youtube.com/@otuti"},
        {"rotulo": "TikTok", "url": "https://www.tiktok.com/@uaieotuti"},
        {"rotulo": "Instagram", "url": "https://www.instagram.com/otuti_70/"},
        {"rotulo": "Otuti Joga", "url": "https://www.youtube.com/@otutiJoga"},
        {"rotulo": "Seja membro", "url": "https://www.youtube.com/channel/UCrlEoFms0QVAM_RB1rbHZbQ/join"},
        {"rotulo": "PIX", "url": "https://livepix.gg/otuti"},
    ],
}
RE_URL = re.compile(r"https?://[^\s<>\"')\]]+")
IGNORAR = ("/social/otuti/lists", "tuti70.github.io")
GRUPOS_GENERICOS = {"LINKS DE COMPRA", "ONDE COMPRAR", "PRODUTOS DO VÍDEO"}
RE_LOJA_ENTRE_PARENTESES = re.compile(r"\s*\((AliExpress|Mercado Livre|Amazon)\)", re.IGNORECASE)


def _aparar(texto):
    """Tira enfeite das pontas (emoji, marcador, dois-pontos), mas mantém parênteses."""
    return re.sub(r"^[^\w(]+|[^\w)]+$", "", texto)


def _fim(linha):
    return "seja membro" in linha.lower() or linha.strip().startswith("___")


def _grupo(linha):
    """'MEU PC:' vira 'MEU PC'. Linha que não é título devolve None."""
    t = linha.strip()
    if not t.endswith(":") or RE_URL.search(t):
        return None
    nome = _aparar(t[:-1])
    if not nome or nome != nome.upper() or not any(c.isalpha() for c in nome):
        return None
    return "" if nome in GRUPOS_GENERICOS else nome


def _rotulo(linha):
    texto = RE_URL.sub("", linha).replace("https:", "")
    texto = re.sub(r"🔗\s*(Link)?", "", texto)
    return _aparar(RE_LOJA_ENTRE_PARENTESES.sub("", texto))


def extrair_produtos(descricao):
    produtos, pulados, vistos = [], [], set()
    grupo, anterior = "", ""  # anterior = última linha com texto e sem link (nome pros links de baixo)
    for linha in (descricao or "").splitlines():
        if _fim(linha):
            break
        g = _grupo(linha)
        if g is not None:
            grupo = g
            anterior = ""
            continue
        for m in RE_URL.finditer(linha):
            url = m.group(0).rstrip(".,;:!?")
            if any(i in url for i in IGNORAR) or url in vistos:
                continue
            loja = loja_de(url)
            if not loja:
                pulados.append({"url": url, "linha": linha.strip()})
                continue
            nome = _rotulo(linha) or _rotulo(anterior)
            vistos.add(url)
            produtos.append({"nome": nome, "url": url, "loja": loja, "grupo": grupo})
        if linha.strip() and not RE_URL.search(linha):
            anterior = linha
    return produtos, pulados


def _video(v, slug, produtos):
    return {"slug": slug, "youtube": v["id"], "titulo": v["titulo"], "data": v["data"],
            "views": int(v.get("views") or 0), "destaque": False, "produtos": produtos}


def estreia(videos_yt):
    longos = sorted((v for v in videos_yt if v.get("tipo") != "short"), key=lambda v: v["data"], reverse=True)
    itens, sem, pulados, usados = [], [], {}, set()
    for v in longos:
        produtos, pul = extrair_produtos(v.get("descricao"))
        if not produtos:
            sem.append(v)
            continue
        base = slug = slugificar(v["titulo"])
        n = 2
        while slug in usados:
            slug, n = f"{base}-{n}", n + 1
        usados.add(slug)
        itens.append(_video(v, slug, produtos))
        if pul:
            pulados[slug] = pul
    return {"perfil": copy.deepcopy(PERFIL), "videos": itens}, sem, pulados


def adicionar(vitrine, video_yt, slug):
    if not RE_SLUG.fullmatch(slug):
        raise ValueError(f"slug fora do padrão: {slug}")
    if any(v["slug"] == slug for v in vitrine["videos"]):
        raise ValueError(f"slug já existe: {slug}")
    if any(v["youtube"] == video_yt["id"] for v in vitrine["videos"]):
        raise ValueError(f"vídeo já está na vitrine: {video_yt['id']}")
    produtos, _ = extrair_produtos(video_yt.get("descricao"))
    if not produtos:
        raise ValueError("a descrição não tem nenhum link de loja")
    novo = _video(video_yt, slug, produtos)
    vitrine["videos"].append(novo)
    vitrine["videos"].sort(key=lambda v: v["data"], reverse=True)
    return novo


def revisao_md(vitrine, sem_produto, pulados):
    linhas = ["# 🔎 Revisão da estreia da vitrine", "",
              f"**{len(vitrine['videos'])} vídeos** com produto. Confere se o nome e a loja de cada um estão certos.", "",
              "---", ""]
    for v in vitrine["videos"]:
        linhas += [f"## {v['titulo']}", "", f"Endereço: `tuti70.github.io/#{v['slug']}`", ""]
        grupo = None
        for p in v["produtos"]:
            if p["grupo"] != grupo:
                grupo = p["grupo"]
                if grupo:
                    linhas += ["", f"**{grupo}**", ""]
            linhas.append(f"- {p['nome'] or '⚠️ SEM NOME'} · {p['loja']} · {p['url']}")
        if pulados.get(v["slug"]):
            linhas += ["", "Links que **não entraram** (não são de loja):", ""]
            linhas += [f"- {p['url']}" for p in pulados[v["slug"]]]
        linhas += ["", "---", ""]
    if sem_produto:
        linhas += ["## ⚪ Vídeos sem nenhum link de loja (ficaram de fora)", ""]
        linhas += [f"- {v['titulo']} (https://youtu.be/{v['id']})" for v in sem_produto]
    return "\n".join(linhas) + "\n"


def main(argv=None):
    getattr(sys.stdout, "reconfigure", lambda **_: None)(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--canal", default=str(CANAL_YT))
    ap.add_argument("--video")
    ap.add_argument("--slug")
    ap.add_argument("--forcar", action="store_true")
    a = ap.parse_args(argv)
    videos_yt = json.loads(open(a.canal, encoding="utf-8").read())["videos"]

    if a.video:
        video = next((v for v in videos_yt if v["id"] == a.video), None)
        if not video or not a.slug:
            print("❌ vídeo não achado nos dados do Painel (abra o Painel pra ele atualizar) ou faltou --slug")
            return 1
        vitrine = ler(VITRINE)
        try:
            novo = adicionar(vitrine, video, a.slug)
        except ValueError as e:
            print(f"❌ {e}")
            return 1
        gravar(vitrine, VITRINE)
        print(f"✅ {novo['titulo']}: {len(novo['produtos'])} produtos → tuti70.github.io/#{novo['slug']}")
        return 0

    if VITRINE.exists() and not a.forcar:
        print("❌ vitrine.json já existe. Use --video pra adicionar, ou --forcar pra refazer tudo.")
        return 1
    vitrine, sem, pulados = estreia(videos_yt)
    gravar(vitrine, VITRINE)
    (RAIZ / "revisao-estreia.md").write_text(revisao_md(vitrine, sem, pulados), "utf-8")
    print(f"✅ {len(vitrine['videos'])} vídeos, {sum(len(v['produtos']) for v in vitrine['videos'])} produtos, "
          f"{len(sem)} sem link de loja. Revisão em revisao-estreia.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
