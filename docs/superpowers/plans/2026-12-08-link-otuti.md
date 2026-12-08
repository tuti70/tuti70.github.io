# Link do Otuti (vitrine por vídeo): plano de construção

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publicar em https://tuti70.github.io uma vitrine de afiliado por vídeo do canal Otuti, alimentada por um `vitrine.json`.

**Architecture:** Site estático (HTML + CSS + JS puro, sem build) que lê o `vitrine.json` no navegador. Scripts Python em `ferramentas/` montam e conferem esse JSON a partir dos dados que o Painel do Criador já coleta (`V:\Claude\painel\dados\canais\yt-otuti.json`). Publicação = `git push` pro repositório `tuti70/tuti70.github.io` (GitHub Pages de usuário).

**Tech Stack:** Python 3.14 + pytest 9 (ferramentas), JavaScript puro + `node:test` (Node 24) pras funções da página, GitHub Pages.

**Spec:** `V:\Claude\link-otuti\docs\superpowers\specs\2026-12-08-link-otuti-design.md`

## Global Constraints

- Endereço: `https://tuti70.github.io`. Repositório: `tuti70/tuti70.github.io`, branch `main`, raiz do repo
- Pasta local: `V:\Claude\link-otuti` (git já iniciado, branch `main`, 1 commit com o spec)
- **Pegou o Esquema NUNCA aparece** (nem `pegouoesquema`, nem "Pegou o Esquema")
- Sem build, sem framework, sem dependência npm/pip além do pytest
- Lojas aceitas: `Mercado Livre`, `Amazon`, `AliExpress`, `Site oficial`, `Leroy Merlin`
- `slug`: minúsculo, sem acento, palavras separadas por hífen, único. **Depois de publicado, slug não muda** (vai nas descrições do YouTube)
- Visual: fundo `#0f0f0f`, blocos `#1f1f1f` / `#272727`, texto `#f1f1f1`, secundário `#aaaaaa`, botão comprar `#cc0000`, fonte Roboto
- Links de compra: `target="_blank" rel="noopener sponsored"`
- Produto sem link ("saiu de linha") não entra
- Textos que ele lê (README, revisão): MD visual, frases curtas, espaçado (ele tem dislexia), em português
- Commits terminam com: `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
- Ações públicas (criar repositório, primeiro push) só depois do OK dele no chat

## Mapa de arquivos

| Arquivo | Responsabilidade |
|---|---|
| `ferramentas/vitrine_lib.py` | Constantes (lojas, caminhos), `loja_de`, `slugificar`, `sem_acento`, `ler`, `gravar` |
| `ferramentas/checar.py` | `erros(vitrine) -> list[str]` + CLI que sai com código 1 se tiver erro |
| `ferramentas/importar.py` | `extrair_produtos`, `estreia`, `adicionar`, `revisao_md` + CLI |
| `ferramentas/destaques.py` | `aplicar(vitrine, videos_yt, n=6)` + CLI |
| `tests/conftest.py` | Põe `ferramentas/` no `sys.path` |
| `tests/test_*.py` | Testes pytest de cada script |
| `vitrine-core.js` | Funções puras da página (busca, ordem, destaques, slug, texto do botão) |
| `tests/vitrine-core.test.js` | Testes `node:test` do `vitrine-core.js` |
| `index.html`, `estilo.css`, `app.js` | A página |
| `tests/exemplo-vitrine.json` | Vitrine pequena pra testar a página antes dos dados reais |
| `vitrine.json`, `foto.jpg` | Conteúdo real |
| `_config.yml` | Tira `docs/`, `ferramentas/`, `tests/`, `README.md` do site publicado |
| `README.md` | Como mexer (pra ele) |
| `V:\Claude\painel\painel.py`, `web/app.js`, `config.json`, `tests/test_painel.py` | Painel confere os links da vitrine |
| `C:\Users\otuti\.claude\skills\publicar\SKILL.md`, `modelo-descricao.md` | /publicar alimenta a vitrine |

---

### Task 1: Peças comuns + conferência do `vitrine.json`

**Files:**
- Create: `ferramentas/vitrine_lib.py`
- Create: `ferramentas/checar.py`
- Create: `tests/conftest.py`
- Test: `tests/test_vitrine_lib.py`, `tests/test_checar.py`

**Interfaces:**
- Produces:
  - `vitrine_lib.RAIZ: Path`, `vitrine_lib.VITRINE: Path` (= `RAIZ / "vitrine.json"`), `vitrine_lib.CANAL_YT: Path` (= `Path("V:/Claude/painel/dados/canais/yt-otuti.json")`)
  - `vitrine_lib.LOJAS: tuple[str, ...]`, `vitrine_lib.RE_SLUG: re.Pattern`
  - `vitrine_lib.sem_acento(texto: str) -> str`
  - `vitrine_lib.loja_de(url: str) -> str | None`
  - `vitrine_lib.slugificar(titulo: str, max_palavras: int = 4) -> str`
  - `vitrine_lib.ler(caminho=VITRINE) -> dict`, `vitrine_lib.gravar(dados: dict, caminho=VITRINE) -> None`
  - `checar.erros(vitrine: dict) -> list[str]`, `checar.main(caminho=VITRINE) -> int`

- [ ] **Step 1: Criar `tests/conftest.py`**

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "ferramentas"))
```

- [ ] **Step 2: Escrever os testes que falham**

`tests/test_vitrine_lib.py`:

```python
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
```

`tests/test_checar.py`:

```python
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
```

- [ ] **Step 3: Rodar e ver falhar**

Run: `cd V:/Claude/link-otuti && python -m pytest tests -q`
Expected: FAIL com `ModuleNotFoundError: No module named 'vitrine_lib'`

- [ ] **Step 4: Escrever `ferramentas/vitrine_lib.py`**

```python
"""Peças comuns dos scripts da vitrine."""
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlparse

RAIZ = Path(__file__).resolve().parent.parent
VITRINE = RAIZ / "vitrine.json"
CANAL_YT = Path("V:/Claude/painel/dados/canais/yt-otuti.json")
LOJAS = ("Mercado Livre", "Amazon", "AliExpress", "Site oficial", "Leroy Merlin")
SITES_OFICIAIS = ("fifinemicrophone.com", "logitech.com", "meupositivo.com.br")
RE_SLUG = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
PALAVRAS_VAZIAS = {"a", "o", "e", "as", "os", "de", "do", "da", "dos", "das", "no", "na", "nos", "nas",
                   "um", "uma", "pra", "para", "com", "que", "isso", "meu", "minha", "eu", "e"}


def sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def _host_e(host, dominio):
    return host == dominio or host.endswith("." + dominio)


def loja_de(url):
    host = (urlparse(url).hostname or "").lower()
    if host == "meli.la" or "mercadolivre.com" in host:
        return "Mercado Livre"
    if host in ("amzn.to", "a.co") or "amazon.com" in host:
        return "Amazon"
    if "aliexpress." in host:
        return "AliExpress"
    if _host_e(host, "leroymerlin.com.br"):
        return "Leroy Merlin"
    if any(_host_e(host, s) for s in SITES_OFICIAIS):
        return "Site oficial"
    return None


def slugificar(titulo, max_palavras=4):
    palavras = re.findall(r"[a-z0-9]+", sem_acento(titulo).lower())
    uteis = [p for p in palavras if p not in PALAVRAS_VAZIAS]
    return "-".join(uteis[:max_palavras]) or "video"


def ler(caminho=VITRINE):
    return json.loads(Path(caminho).read_text("utf-8"))


def gravar(dados, caminho=VITRINE):
    Path(caminho).write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", "utf-8")
```

- [ ] **Step 5: Escrever `ferramentas/checar.py`**

```python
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
```

- [ ] **Step 6: Rodar e ver passar**

Run: `cd V:/Claude/link-otuti && python -m pytest tests -q`
Expected: todos PASS (33 testes)

- [ ] **Step 7: Commit**

```bash
cd V:/Claude/link-otuti
git add ferramentas/vitrine_lib.py ferramentas/checar.py tests/conftest.py tests/test_vitrine_lib.py tests/test_checar.py
git commit -m "Conferência do vitrine.json (checar.py) e peças comuns

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 2: Importador (descrições → `vitrine.json`)

**Files:**
- Create: `ferramentas/importar.py`
- Test: `tests/test_importar.py`
- Modify: `.gitignore` (acrescentar `revisao-estreia.md`)

**Interfaces:**
- Consumes: `vitrine_lib.loja_de`, `slugificar`, `ler`, `gravar`, `VITRINE`, `CANAL_YT`, `RAIZ`
- Produces:
  - `importar.PERFIL: dict` (perfil fixo do Otuti)
  - `importar.extrair_produtos(descricao: str) -> tuple[list[dict], list[dict]]` → `(produtos, pulados)`; produto = `{"nome", "url", "loja", "grupo"}`; pulado = `{"url", "linha"}`
  - `importar.estreia(videos_yt: list[dict]) -> tuple[dict, list[dict], dict]` → `(vitrine, sem_produto, pulados_por_slug)`
  - `importar.adicionar(vitrine: dict, video_yt: dict, slug: str) -> dict` (devolve o vídeo novo; `ValueError` se slug/id já existe ou não tem produto)
  - `importar.revisao_md(vitrine, sem_produto, pulados) -> str`
  - CLI: `python ferramentas/importar.py [--forcar] [--canal CAMINHO]` e `python ferramentas/importar.py --video ID --slug SLUG`
- Formato de um vídeo do `yt-otuti.json` (entrada): `{"id", "titulo", "url", "data", "views", "tipo": "video"|"short", "descricao"}`

- [ ] **Step 1: Escrever os testes que falham**

`tests/test_importar.py`:

```python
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
```

- [ ] **Step 2: Rodar e ver falhar**

Run: `cd V:/Claude/link-otuti && python -m pytest tests/test_importar.py -q`
Expected: FAIL com `ModuleNotFoundError: No module named 'importar'`

- [ ] **Step 3: Escrever `ferramentas/importar.py`**

```python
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
GRUPOS_GENERICOS = {"LINKS DE COMPRA", "ONDE COMPRAR"}


def _fim(linha):
    return "seja membro" in linha.lower() or linha.strip().startswith("___")


def _grupo(linha):
    """'MEU PC:' vira 'MEU PC'. Linha que não é título devolve None."""
    t = linha.strip()
    if not t.endswith(":") or RE_URL.search(t):
        return None
    nome = t[:-1].strip()
    if not nome or nome != nome.upper() or not any(c.isalpha() for c in nome):
        return None
    return "" if nome in GRUPOS_GENERICOS else nome


def _rotulo(linha):
    return RE_URL.sub("", linha).replace("https:", "").strip().strip(":-–—|•").strip()


def extrair_produtos(descricao):
    produtos, pulados, vistos = [], [], set()
    grupo, anterior = "", ""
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
            nome = _rotulo(linha) or (_rotulo(anterior) if anterior and not RE_URL.search(anterior) else "")
            vistos.add(url)
            produtos.append({"nome": nome, "url": url, "loja": loja, "grupo": grupo})
        if linha.strip():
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
```

- [ ] **Step 4: Rodar e ver passar**

Run: `cd V:/Claude/link-otuti && python -m pytest tests -q`
Expected: todos PASS

- [ ] **Step 5: `.gitignore` e commit**

Acrescentar a linha `revisao-estreia.md` no `.gitignore` (é só pra ele revisar, não vai pro site).

```bash
cd V:/Claude/link-otuti
printf 'revisao-estreia.md\n' >> .gitignore
git add .gitignore ferramentas/importar.py tests/test_importar.py
git commit -m "Importador: descrições do Painel viram o vitrine.json

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 3: Mais vistos (`destaques.py`)

**Files:**
- Create: `ferramentas/destaques.py`
- Test: `tests/test_destaques.py`

**Interfaces:**
- Consumes: `vitrine_lib.CANAL_YT`, `VITRINE`, `ler`, `gravar`
- Produces: `destaques.aplicar(vitrine: dict, videos_yt: list[dict], n: int = 6) -> list[str]` (slugs do top, do mais visto pro menos); `destaques.main(argv=None) -> int`

- [ ] **Step 1: Escrever os testes que falham**

`tests/test_destaques.py`:

```python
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
```

- [ ] **Step 2: Rodar e ver falhar**

Run: `cd V:/Claude/link-otuti && python -m pytest tests/test_destaques.py -q`
Expected: FAIL com `ModuleNotFoundError: No module named 'destaques'`

- [ ] **Step 3: Escrever `ferramentas/destaques.py`**

```python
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
```

- [ ] **Step 4: Rodar e ver passar**

Run: `cd V:/Claude/link-otuti && python -m pytest tests -q`
Expected: todos PASS

- [ ] **Step 5: Commit**

```bash
cd V:/Claude/link-otuti
git add ferramentas/destaques.py tests/test_destaques.py
git commit -m "Mais vistos: views do Painel e top 6

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 4: Funções da página (`vitrine-core.js`)

**Files:**
- Create: `vitrine-core.js`
- Test: `tests/vitrine-core.test.js`

**Interfaces:**
- Produces (no navegador: `window.VitrineCore`; no Node: `module.exports`):
  - `normalizar(texto) -> string` (sem acento, minúsculo, sem espaço nas pontas)
  - `filtrar(videos, termo) -> videos` (todas as palavras do termo precisam estar no título ou no nome de algum produto)
  - `ordenar(videos) -> videos` (cópia, data mais nova primeiro)
  - `destaques(videos) -> videos` (só `destaque: true`, mais visto primeiro)
  - `acharSlug(videos, hash) -> video | null` (aceita `"#slug"` ou `"slug"`)
  - `textoBotao(loja) -> string`
  - `capa(youtubeId) -> string` (URL da thumb `mqdefault`)
  - `agrupar(produtos) -> [{grupo, itens}]` (grupos consecutivos, na ordem)

- [ ] **Step 1: Escrever os testes que falham**

`tests/vitrine-core.test.js`:

```js
const test = require("node:test");
const assert = require("node:assert/strict");
const C = require("../vitrine-core.js");

const V = [
  { slug: "lampada-elgin", titulo: "Lâmpada Elgin 30W", data: "2024-05-10", views: 50, destaque: true,
    produtos: [{ nome: "Lâmpada Inteligente", grupo: "" }] },
  { slug: "monitor-oled", titulo: "Monitor OLED", data: "2025-05-08", views: 41000, destaque: true,
    produtos: [{ nome: "Samsung Odyssey G6", grupo: "" }, { nome: "Suporte", grupo: "MESA" }, { nome: "Braço", grupo: "MESA" }] },
  { slug: "mochila", titulo: "Mochila KF", data: "2023-01-01", views: 5, destaque: false, produtos: [] },
];

test("normalizar tira acento e maiúscula", () => {
  assert.equal(C.normalizar("  LÂMPADA Ação "), "lampada acao");
  assert.equal(C.normalizar(null), "");
});

test("filtrar procura no título e nos produtos, sem acento", () => {
  assert.deepEqual(C.filtrar(V, "lampada").map((v) => v.slug), ["lampada-elgin"]);
  assert.deepEqual(C.filtrar(V, "odyssey").map((v) => v.slug), ["monitor-oled"]);
  assert.deepEqual(C.filtrar(V, "samsung suporte").map((v) => v.slug), ["monitor-oled"]);
  assert.deepEqual(C.filtrar(V, "geladeira"), []);
  assert.equal(C.filtrar(V, "  ").length, 3);
});

test("ordenar põe o mais novo primeiro sem mexer no original", () => {
  assert.deepEqual(C.ordenar(V).map((v) => v.slug), ["monitor-oled", "lampada-elgin", "mochila"]);
  assert.equal(V[0].slug, "lampada-elgin");
});

test("destaques só os marcados, mais visto primeiro", () => {
  assert.deepEqual(C.destaques(V).map((v) => v.slug), ["monitor-oled", "lampada-elgin"]);
});

test("acharSlug", () => {
  assert.equal(C.acharSlug(V, "#monitor-oled").slug, "monitor-oled");
  assert.equal(C.acharSlug(V, "mochila").slug, "mochila");
  assert.equal(C.acharSlug(V, "#nao-existe"), null);
  assert.equal(C.acharSlug(V, ""), null);
});

test("textoBotao por loja", () => {
  assert.equal(C.textoBotao("Mercado Livre"), "Comprar no ML");
  assert.equal(C.textoBotao("Amazon"), "Comprar na Amazon");
  assert.equal(C.textoBotao("AliExpress"), "Comprar no AliExpress");
  assert.equal(C.textoBotao("Site oficial"), "Ver no site oficial");
  assert.equal(C.textoBotao("Leroy Merlin"), "Comprar na Leroy");
  assert.equal(C.textoBotao("Outra"), "Comprar");
});

test("capa", () => {
  assert.equal(C.capa("PXVTfSVLZkQ"), "https://i.ytimg.com/vi/PXVTfSVLZkQ/mqdefault.jpg");
});

test("agrupar junta grupos seguidos", () => {
  const g = C.agrupar(V[1].produtos);
  assert.deepEqual(g.map((x) => [x.grupo, x.itens.length]), [["", 1], ["MESA", 2]]);
  assert.deepEqual(C.agrupar([]), []);
});
```

- [ ] **Step 2: Rodar e ver falhar**

Run: `cd V:/Claude/link-otuti && node --test tests/vitrine-core.test.js`
Expected: FAIL com `Cannot find module '../vitrine-core.js'`

- [ ] **Step 3: Escrever `vitrine-core.js`**

```js
/* Funções puras da vitrine: usadas pela página (window.VitrineCore) e pelos testes (Node). */
(function (raiz) {
  const BOTAO = {
    "Mercado Livre": "Comprar no ML",
    "Amazon": "Comprar na Amazon",
    "AliExpress": "Comprar no AliExpress",
    "Site oficial": "Ver no site oficial",
    "Leroy Merlin": "Comprar na Leroy",
  };

  function normalizar(texto) {
    return String(texto ?? "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
  }

  function filtrar(videos, termo) {
    const partes = normalizar(termo).split(/\s+/).filter(Boolean);
    if (!partes.length) return videos;
    return videos.filter((v) => {
      const alvo = normalizar([v.titulo, ...v.produtos.map((p) => p.nome)].join(" "));
      return partes.every((p) => alvo.includes(p));
    });
  }

  function ordenar(videos) {
    return [...videos].sort((a, b) => b.data.localeCompare(a.data));
  }

  function destaques(videos) {
    return videos.filter((v) => v.destaque).sort((a, b) => b.views - a.views);
  }

  function acharSlug(videos, hash) {
    const slug = decodeURIComponent(String(hash ?? "").replace(/^#/, ""));
    return (slug && videos.find((v) => v.slug === slug)) || null;
  }

  function textoBotao(loja) {
    return BOTAO[loja] || "Comprar";
  }

  function capa(id) {
    return `https://i.ytimg.com/vi/${encodeURIComponent(id)}/mqdefault.jpg`;
  }

  function agrupar(produtos) {
    const grupos = [];
    for (const p of produtos) {
      const g = p.grupo || "";
      if (!grupos.length || grupos[grupos.length - 1].grupo !== g) grupos.push({ grupo: g, itens: [] });
      grupos[grupos.length - 1].itens.push(p);
    }
    return grupos;
  }

  const api = { normalizar, filtrar, ordenar, destaques, acharSlug, textoBotao, capa, agrupar };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else raiz.VitrineCore = api;
})(typeof window !== "undefined" ? window : globalThis);
```

- [ ] **Step 4: Rodar e ver passar**

Run: `cd V:/Claude/link-otuti && node --test tests/vitrine-core.test.js`
Expected: `# pass 8`, `# fail 0`

- [ ] **Step 5: Commit**

```bash
cd V:/Claude/link-otuti
git add vitrine-core.js tests/vitrine-core.test.js
git commit -m "Funções da página: busca, ordem, destaques, slug, botões

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 5: A página (`index.html`, `estilo.css`, `app.js`)

**Files:**
- Create: `index.html`, `estilo.css`, `app.js`, `tests/exemplo-vitrine.json`

**Interfaces:**
- Consumes: `window.VitrineCore` (Task 4). Formato do `vitrine.json` do spec (perfil + videos com `slug, youtube, titulo, data, views, destaque, produtos[{nome,url,loja,grupo}]`)
- Produces: a página. `app.js` lê `vitrine.json` por padrão, ou o arquivo do parâmetro `?dados=` (só pra teste local: `?dados=tests/exemplo-vitrine.json`)

- [ ] **Step 1: Criar `tests/exemplo-vitrine.json`**

```json
{
  "perfil": {
    "nome": "Otuti",
    "frase": "Carro, setup e tecnologia",
    "foto": "foto.jpg",
    "botoes": [
      { "rotulo": "YouTube", "url": "https://www.youtube.com/@otuti" },
      { "rotulo": "TikTok", "url": "https://www.tiktok.com/@uaieotuti" },
      { "rotulo": "PIX", "url": "https://livepix.gg/otuti" }
    ]
  },
  "videos": [
    { "slug": "monitor-oled", "youtube": "9gQOYHw4bOQ", "titulo": "Monitor OLED e tudo isso mesmo? SAMSUNG Odyssey OLED G6", "data": "2025-05-08", "views": 41000, "destaque": true,
      "produtos": [
        { "nome": "Monitor Samsung Odyssey OLED G6 360Hz", "url": "https://meli.la/1FbHipG", "loja": "Mercado Livre", "grupo": "" },
        { "nome": "Suporte de monitor", "url": "https://amzn.to/4aWEy6L", "loja": "Amazon", "grupo": "MESA" }
      ] },
    { "slug": "lampada-elgin", "youtube": "PXVTfSVLZkQ", "titulo": "Lâmpada Elgin 30W", "data": "2024-05-10", "views": 900, "destaque": true,
      "produtos": [ { "nome": "Lâmpada Inteligente Elgin Color RGB 30W", "url": "https://amzn.to/4aWEy6L", "loja": "Amazon", "grupo": "" } ] },
    { "slug": "capa-quebrada", "youtube": "xxxxxxxxxxx", "titulo": "Vídeo com capa que não existe", "data": "2023-01-01", "views": 1, "destaque": false,
      "produtos": [ { "nome": "Braço FIFINE BM88", "url": "https://s.click.aliexpress.com/e/_DBujazP", "loja": "AliExpress", "grupo": "" } ] }
  ]
}
```

- [ ] **Step 2: Criar `index.html`**

```html
<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Otuti | produtos dos vídeos</title>
  <meta name="description" content="Todos os produtos que aparecem nos vídeos do Otuti, separados por vídeo.">
  <meta property="og:title" content="Otuti | produtos dos vídeos">
  <meta property="og:description" content="Todos os produtos que aparecem nos vídeos, separados por vídeo.">
  <meta property="og:image" content="https://tuti70.github.io/foto.jpg">
  <meta name="theme-color" content="#0f0f0f">
  <link rel="icon" href="foto.jpg">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="estilo.css">
</head>
<body>
  <div class="pagina">
    <header id="topo"></header>

    <section id="secao-destaques" hidden>
      <h2>🔥 Mais vistos</h2>
      <div id="destaques" class="carrossel"></div>
    </section>

    <div class="busca">
      <input id="busca" type="search" placeholder="🔍 Buscar vídeo ou produto" autocomplete="off" aria-label="Buscar vídeo ou produto">
    </div>

    <main id="lista" aria-live="polite"></main>

    <div id="erro" class="aviso" hidden>
      <p>Volte daqui a pouco 🙏</p>
      <a class="botao-vermelho" href="https://www.youtube.com/@otuti">Ir pro canal</a>
    </div>

    <footer>Links de afiliado: comprando por eles você ajuda o canal, sem pagar nada a mais.</footer>
  </div>

  <script src="vitrine-core.js"></script>
  <script src="app.js"></script>
</body>
</html>
```

- [ ] **Step 3: Criar `estilo.css`**

```css
:root {
  --fundo: #0f0f0f;
  --bloco: #1f1f1f;
  --bloco2: #272727;
  --texto: #f1f1f1;
  --texto2: #aaaaaa;
  --vermelho: #cc0000;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body { margin: 0; background: var(--fundo); color: var(--texto); font-family: Roboto, Arial, sans-serif; }
a { color: inherit; text-decoration: none; }
.pagina { max-width: 560px; margin: 0 auto; padding: 0 0 40px; }

/* Topo */
#topo { text-align: center; padding: 32px 16px 8px; }
.foto { width: 88px; height: 88px; border-radius: 50%; object-fit: cover; background: var(--vermelho); }
#topo h1 { font-size: 24px; margin: 10px 0 2px; }
.frase { color: var(--texto2); font-size: 14px; margin: 0 0 14px; }
.redes { display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; }
.redes a { background: var(--bloco2); padding: 8px 14px; border-radius: 18px; font-size: 13px; font-weight: 500; }
.redes a:hover { background: #3a3a3a; }

/* Mais vistos */
#secao-destaques h2 { font-size: 16px; margin: 22px 16px 10px; }
.carrossel { display: flex; gap: 10px; overflow-x: auto; padding: 0 16px 6px; scroll-snap-type: x mandatory; }
.carrossel a { flex: none; width: 168px; scroll-snap-align: start; }
.carrossel img { width: 100%; aspect-ratio: 16 / 9; object-fit: cover; border-radius: 10px; display: block; background: var(--bloco2); }
.carrossel span { display: block; font-size: 12px; margin-top: 6px; line-height: 1.3; color: var(--texto2);
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }

/* Busca */
.busca { padding: 18px 16px 4px; position: sticky; top: 0; background: var(--fundo); z-index: 2; }
#busca { width: 100%; padding: 12px 16px; border-radius: 22px; border: 1px solid #303030; background: #121212;
  color: var(--texto); font-size: 15px; outline: none; }
#busca:focus { border-color: #1c62b9; }

/* Bloco de vídeo */
.video { background: var(--bloco); border-radius: 14px; margin: 14px 16px; overflow: hidden; scroll-margin-top: 80px;
  transition: box-shadow .3s; }
.video.alvo { box-shadow: 0 0 0 3px var(--vermelho); }
.capa { display: block; position: relative; aspect-ratio: 16 / 9; background: var(--bloco2); }
.capa img { width: 100%; height: 100%; object-fit: cover; display: block; }
.capa .titulo-capa { display: none; }
.capa.sem-capa { display: flex; align-items: center; justify-content: center; padding: 16px; }
.capa.sem-capa .titulo-capa { display: block; font-weight: 700; text-align: center; }
.video h3 { font-size: 15px; line-height: 1.35; margin: 12px 14px 8px; }
.ver { display: inline-block; margin: 0 14px 6px; font-size: 13px; color: var(--texto2); }
.ver:hover { color: var(--texto); }
.grupo { font-size: 11px; font-weight: 700; letter-spacing: .6px; color: var(--texto2); margin: 14px 14px 2px; }
.produto { display: flex; align-items: center; justify-content: space-between; gap: 10px; background: var(--bloco2);
  margin: 8px 10px; padding: 10px 12px; border-radius: 10px; font-size: 14px; }
.produto:last-child { margin-bottom: 12px; }
.produto b { flex: none; background: var(--vermelho); color: #fff; font-size: 12px; font-weight: 500;
  padding: 7px 12px; border-radius: 16px; }
.produto:hover b { background: #e00000; }

/* Avisos */
.aviso { text-align: center; color: var(--texto2); padding: 40px 16px; }
.aviso p { font-size: 16px; margin: 0 0 14px; }
.botao-vermelho, .aviso button { display: inline-block; background: var(--vermelho); color: #fff; border: 0;
  padding: 10px 18px; border-radius: 20px; font: 500 14px Roboto, Arial, sans-serif; cursor: pointer; }
footer { text-align: center; color: #717171; font-size: 12px; padding: 24px 16px 0; }
```

- [ ] **Step 4: Criar `app.js`**

```js
/* Monta a vitrine a partir do vitrine.json. Funções puras ficam no vitrine-core.js. */
(function () {
  const C = window.VitrineCore;
  const $ = (s) => document.querySelector(s);
  const esc = (t) => String(t ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const youtube = (id) => `https://youtu.be/${encodeURIComponent(id)}`;
  let VIDEOS = [];

  function htmlTopo(p) {
    const botoes = (p.botoes || []).map((b) =>
      `<a href="${esc(b.url)}" target="_blank" rel="noopener">${esc(b.rotulo)}</a>`).join("");
    return `<img class="foto" src="${esc(p.foto)}" alt="">
      <h1>${esc(p.nome)}</h1>
      <p class="frase">${esc(p.frase)}</p>
      <nav class="redes">${botoes}</nav>`;
  }

  function htmlDestaque(v) {
    return `<a href="#${esc(v.slug)}"><img src="${C.capa(v.youtube)}" alt="" loading="lazy"><span>${esc(v.titulo)}</span></a>`;
  }

  function htmlProduto(p) {
    return `<a class="produto" href="${esc(p.url)}" target="_blank" rel="noopener sponsored">
      <span>${esc(p.nome)}</span><b>${esc(C.textoBotao(p.loja))}</b></a>`;
  }

  function htmlVideo(v) {
    const produtos = C.agrupar(v.produtos).map((g) =>
      (g.grupo ? `<div class="grupo">${esc(g.grupo)}</div>` : "") + g.itens.map(htmlProduto).join("")).join("");
    return `<article class="video" id="${esc(v.slug)}">
      <a class="capa" href="${youtube(v.youtube)}" target="_blank" rel="noopener">
        <img src="${C.capa(v.youtube)}" alt="" loading="lazy">
        <span class="titulo-capa">${esc(v.titulo)}</span>
      </a>
      <h3>${esc(v.titulo)}</h3>
      <a class="ver" href="${youtube(v.youtube)}" target="_blank" rel="noopener">▶ Ver vídeo</a>
      ${produtos}
    </article>`;
  }

  function mostrarLista(termo) {
    const achados = C.filtrar(VIDEOS, termo);
    $("#lista").innerHTML = achados.length
      ? achados.map(htmlVideo).join("")
      : `<div class="aviso"><p>Nada encontrado 🤔</p><button type="button" id="limpar">Limpar busca</button></div>`;
    const limpar = $("#limpar");
    if (limpar) limpar.onclick = () => { $("#busca").value = ""; mostrarLista(""); };
  }

  function irPara(hash) {
    const v = C.acharSlug(VIDEOS, hash);
    if (!v) return;
    if (!document.getElementById(v.slug)) { $("#busca").value = ""; mostrarLista(""); }
    const el = document.getElementById(v.slug);
    document.querySelectorAll(".video.alvo").forEach((x) => x.classList.remove("alvo"));
    el.classList.add("alvo");
    el.scrollIntoView({ block: "start" });
  }

  function capaQuebrada(ev) {
    const img = ev.target;
    if (img.tagName !== "IMG" || !img.parentNode.classList.contains("capa")) return;
    img.parentNode.classList.add("sem-capa");
    img.remove();
  }

  function mostrarErro() {
    $("#erro").hidden = false;
    $(".busca").hidden = true;
  }

  async function iniciar() {
    const arquivo = new URLSearchParams(location.search).get("dados") || "vitrine.json";
    let dados;
    try {
      const r = await fetch(arquivo, { cache: "no-cache" });
      if (!r.ok) throw new Error(r.status);
      dados = await r.json();
      if (!Array.isArray(dados.videos)) throw new Error("sem vídeos");
    } catch (e) {
      console.error("vitrine:", e);
      mostrarErro();
      return;
    }
    VIDEOS = C.ordenar(dados.videos);
    $("#topo").innerHTML = htmlTopo(dados.perfil || {});
    const top = C.destaques(VIDEOS);
    if (top.length) {
      $("#destaques").innerHTML = top.map(htmlDestaque).join("");
      $("#secao-destaques").hidden = false;
    }
    document.addEventListener("error", capaQuebrada, true);
    $("#busca").addEventListener("input", (e) => mostrarLista(e.target.value));
    mostrarLista("");
    window.addEventListener("hashchange", () => irPara(location.hash));
    if (location.hash) irPara(location.hash);
  }

  iniciar();
})();
```

> Por que `?dados=`: dá pra testar a página com `tests/exemplo-vitrine.json` antes de existir o `vitrine.json` real. Não muda nada pra quem visita.

- [ ] **Step 5: Conferir no Chrome (tamanho de celular)**

Servidor local:

Run (Bash, `run_in_background: true`): `cd V:/Claude/link-otuti && python -m http.server 8090`

Carregar as ferramentas do Chrome numa chamada só (ToolSearch `select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__resize_window,mcp__claude-in-chrome__read_console_messages,mcp__claude-in-chrome__find`), abrir aba nova, `resize_window` 390x844, e conferir com screenshot:

| Endereço | Esperado |
|---|---|
| `http://localhost:8090/?dados=tests/exemplo-vitrine.json` | Topo com 3 botões; carrossel com Monitor OLED primeiro e Lâmpada depois; 3 blocos (Monitor, Lâmpada, Capa quebrada); grupo "MESA" no Monitor; botões "Comprar no ML", "Comprar na Amazon", "Comprar no AliExpress" |
| mesmo + digitar `lampada` na busca | Só o bloco da Lâmpada |
| mesmo + digitar `geladeira` | "Nada encontrado 🤔" + botão "Limpar busca" que volta os 3 |
| `http://localhost:8090/?dados=tests/exemplo-vitrine.json#lampada-elgin` | Página já rolada no bloco da Lâmpada, com contorno vermelho |
| tocar no Monitor no carrossel | Rola até o bloco do Monitor e ele ganha o contorno |
| bloco "Vídeo com capa que não existe" | Fundo cinza com o título no lugar da capa (o YouTube devolve uma imagem cinza 120x90 pra id inexistente: se aparecer essa imagem em vez do título, tudo bem, a regra de erro só cobre falha de carregamento) |
| `http://localhost:8090/?dados=nao-existe.json` | "Volte daqui a pouco 🙏" + botão "Ir pro canal", busca escondida |
| `read_console_messages` com pattern `vitrine` | Só o erro esperado do teste `nao-existe.json`, nada mais |

Depois, `resize_window` 1280x800 e conferir que a página fica centralizada com no máximo 560 px.

Se algo não bater, corrigir antes do commit.

- [ ] **Step 6: Commit**

```bash
cd V:/Claude/link-otuti
git add index.html estilo.css app.js tests/exemplo-vitrine.json
git commit -m "Página da vitrine: topo, mais vistos, busca e blocos por vídeo

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 6: Dados reais da estreia + revisão dele

**Files:**
- Create: `vitrine.json` (gerado), `foto.jpg` (cópia), `revisao-estreia.md` (gerado, fora do git)

**Interfaces:**
- Consumes: `importar.py`, `destaques.py`, `checar.py` (Tasks 1–3); `V:\Claude\painel\dados\canais\yt-otuti.json`; `V:\Claude\canal-otuti\inscreva-se-yt\avatar.jpg`

- [ ] **Step 1: Copiar a foto do canal**

```bash
cp "V:/Claude/canal-otuti/inscreva-se-yt/avatar.jpg" V:/Claude/link-otuti/foto.jpg
ls -l V:/Claude/link-otuti/foto.jpg
```

Se passar de 300 KB, reduzir pra 256x256 (ffmpeg, caminho na skill `buscador`): `ffmpeg -i avatar.jpg -vf scale=256:256 -q:v 3 foto.jpg`.

- [ ] **Step 2: Rodar o importador**

Run: `cd V:/Claude/link-otuti && python ferramentas/importar.py`
Expected: `✅ N vídeos, M produtos, K sem link de loja. Revisão em revisao-estreia.md`, com N perto de 37.

- [ ] **Step 3: Mais vistos + conferência**

Run: `cd V:/Claude/link-otuti && python ferramentas/destaques.py && python ferramentas/checar.py`
Expected: `🔥 Mais vistos: ...` (6 slugs) e `✅ vitrine ok: N vídeos`.

Se o `checar.py` acusar produto sem nome: abrir o `vitrine.json`, completar o `nome` com o texto da descrição e rodar de novo.

- [ ] **Step 4: Ler a revisão antes de mostrar pra ele**

Ler `revisao-estreia.md` inteiro e corrigir no `vitrine.json` o que estiver claramente errado:
- nome de produto cortado ou estranho
- slug feio ou confuso (ex.: `eu-errei-entenda-real`) → trocar por algo curto (`ghosting-burn-in`). Ainda não foi publicado, então pode mudar
- link de crédito/tutorial que entrou como produto

Depois, rodar de novo `python ferramentas/checar.py` e regerar a revisão com os dados corrigidos:

```bash
cd V:/Claude/link-otuti && python -X utf8 -c "
import sys; sys.path.insert(0, 'ferramentas')
import json, importar, vitrine_lib
v = vitrine_lib.ler()
_, sem, pul = importar.estreia(json.load(open(vitrine_lib.CANAL_YT, encoding='utf-8'))['videos'])
open('revisao-estreia.md', 'w', encoding='utf-8').write(importar.revisao_md(v, sem, pul))
"
```

(os `pulados` vêm dos slugs originais: se um slug mudou, os pulados daquele vídeo somem da revisão, e tudo bem)

- [ ] **Step 5: Ver a página com os dados reais**

Com o servidor da Task 5 rodando: `http://localhost:8090/` no Chrome em 390x844. Screenshot do topo e de um bloco de setup (com grupos).

- [ ] **Step 6: CHECKPOINT: ele revisa**

Mandar pra ele, no chat:
- o link do `revisao-estreia.md` (`[revisao-estreia.md](Claude/link-otuti/revisao-estreia.md)`)
- quantos vídeos e produtos entraram, quais ficaram de fora
- o screenshot da página

**Parar e esperar o OK.** Aplicar no `vitrine.json` o que ele pedir, rodar `checar.py` de novo.

- [ ] **Step 7: Commit**

```bash
cd V:/Claude/link-otuti
git add vitrine.json foto.jpg
git commit -m "Conteúdo da estreia: vídeos e produtos do Otuti

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 7: README, `_config.yml` e Obsidian

**Files:**
- Create: `README.md`, `_config.yml`
- Modify: `V:\Claude\Início.md` (a linha do Link do Otuti passa a apontar pro README)

- [ ] **Step 1: Criar `_config.yml`** (o GitHub Pages usa Jekyll: isso tira as pastas internas do site publicado)

```yaml
exclude:
  - docs
  - ferramentas
  - tests
  - README.md
```

- [ ] **Step 2: Criar `README.md`**

````markdown
↩ [[Início]] · [[canal-otuti/README|Otuti]] · [[2026-12-08-link-otuti-design|Desenho]]

# 🔗 Link do Otuti

**No ar:** https://tuti70.github.io

Vitrine dos produtos de cada vídeo do Otuti.
Tudo o que aparece na página vem do arquivo **`vitrine.json`**.

---

## ✏️ Trocar um link sozinho (pelo site do GitHub)

1. Abre https://github.com/tuti70/tuti70.github.io/blob/main/vitrine.json
2. Clica no **lápis** (Edit), em cima à direita
3. Acha o produto (**Ctrl+F**), troca só o link entre as aspas
4. Clica em **Commit changes** e confirma
5. Em **1 minuto** a página atualiza

⚠️ Não apague vírgula nem aspas. Se a página mostrar "Volte daqui a pouco", foi isso: me chama que eu arrumo.

⚠️ Não troque o **slug** de um vídeo que já saiu: ele está nas descrições do YouTube.

---

## 🎬 Vídeo novo (eu faço)

1. Ele posta o vídeo e abre o **Painel** (pra ele pegar a descrição nova)
2. Eu rodo:

```
python ferramentas/importar.py --video <id do YouTube> --slug <nome-curto>
python ferramentas/destaques.py
python ferramentas/checar.py
git add vitrine.json
git commit -m "Vídeo novo: <nome>"
git push
```

3. Na descrição vai a linha: `🛒 Todos os produtos: https://tuti70.github.io/#<nome-curto>`

---

## 🧰 Comandos

| Comando | O que faz |
|---|---|
| `python ferramentas/checar.py` | Confere o `vitrine.json` (roda **sempre** antes do push) |
| `python ferramentas/destaques.py` | Atualiza as views e os 6 mais vistos |
| `python -m pytest tests -q` | Testes das ferramentas |
| `node --test tests/vitrine-core.test.js` | Testes da página |
| `python -m http.server 8090` | Ver a página no PC: http://localhost:8090 |

---

## 🚫 Regra

**Pegou o Esquema nunca aparece aqui.** O `checar.py` trava se aparecer.
````

- [ ] **Step 3: Apontar o Início pro README**

No `V:\Claude\Início.md`, trocar:

`- [[2026-12-08-link-otuti-design|🔗 Link do Otuti]]: vitrine por vídeo no link da bio (tuti70.github.io)`

por:

`- [[link-otuti/README|🔗 Link do Otuti]]: vitrine por vídeo no link da bio (tuti70.github.io)`

- [ ] **Step 4: Rodar tudo de novo**

Run: `cd V:/Claude/link-otuti && python -m pytest tests -q && node --test tests/vitrine-core.test.js && python ferramentas/checar.py`
Expected: tudo passa, `✅ vitrine ok`

- [ ] **Step 5: Commit**

```bash
cd V:/Claude/link-otuti
git add README.md _config.yml
git commit -m "README de uso e _config.yml (pastas internas fora do site)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 8: Publicar no GitHub Pages

**Files:** nenhum arquivo novo (remote do git + repositório no GitHub)

**Interfaces:**
- Consumes: repositório local pronto (Tasks 1–7)
- Produces: https://tuti70.github.io no ar

- [ ] **Step 1: CHECKPOINT: pedir o OK dele**

No chat: "Vou criar o repositório **público** `tuti70.github.io` na sua conta e mandar a página. Os links de afiliado ficam visíveis (já são públicos nas descrições). Posso?" **Parar e esperar o sim.**

- [ ] **Step 2: Criar o repositório pelo Chrome**

Ferramentas do Chrome numa chamada só (ToolSearch `select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__find,mcp__claude-in-chrome__form_input,mcp__claude-in-chrome__get_page_text`).

1. Aba nova em `https://github.com/new`. Se pedir login, **ele** faz o login (eu não digito senha)
2. Owner: `tuti70`. Repository name: `tuti70.github.io`. **Public**. **Sem** README, sem .gitignore, sem licença
3. **Create repository**
4. Conferir que `https://github.com/tuti70/tuti70.github.io` abre vazio

- [ ] **Step 3: Primeiro push**

```bash
cd V:/Claude/link-otuti
git remote add origin https://github.com/tuti70/tuti70.github.io.git
git push -u origin main
```

(timeout 600000.) Na primeira vez o Git Credential Manager abre uma janela/navegador: avisar ele pra clicar em **Sign in with your browser** e autorizar. Se o push falhar por autenticação, parar e mostrar o erro pra ele.

- [ ] **Step 4: Esperar o Pages subir**

Run:
```bash
for i in $(seq 1 30); do c=$(curl -s -o /dev/null -w "%{http_code}" https://tuti70.github.io/vitrine.json); echo "$i $c"; [ "$c" = 200 ] && break; sleep 10; done
curl -s -o /dev/null -w "%{http_code}\n" https://tuti70.github.io/docs/superpowers/specs/2026-12-08-link-otuti-design.html
```
Expected: `200` pro `vitrine.json` em até 5 minutos; `404` pro spec (o `_config.yml` funcionou).

Se o `vitrine.json` não chegar a 200: abrir `https://github.com/tuti70/tuti70.github.io/settings/pages` no Chrome e conferir se está "Deploy from a branch" → `main` / `(root)`. Se não estiver, selecionar e salvar.

- [ ] **Step 5: Conferir no Chrome**

`https://tuti70.github.io` em 390x844 e `https://tuti70.github.io/#<um slug real>`: mesmos itens da tabela da Task 5, step 5. Screenshot pra ele.

---

### Task 9: Painel do Criador confere os links da vitrine

**Files (repositório `V:\Claude\painel`, git próprio):**
- Modify: `painel.py` (nova função `links_da_vitrine`; `montar_estado` e a atualização usam ela)
- Modify: `web/app.js:16` (`linkStudio`)
- Modify: `config.json` (chave `"vitrine"`)
- Test: `tests/test_painel.py`

**Interfaces:**
- Consumes: formato do `vitrine.json`; `links.loja(url) -> "mercadolivre"|"amazon"|"aliexpress"|None` (já existe no Painel)
- Produces: `painel.links_da_vitrine(caminho: str | None) -> list[tuple[str, dict]]` → `(url, uso)` com `uso = {"canal": "vitrine", "id": slug, "titulo": "Vitrine: <título>", "url": "https://tuti70.github.io/#<slug>", "views": int, "cresc": 0, "rotulo": nome, "mal_escrito": False}`. Só produtos de loja de afiliado (`links.loja(url)` não vazio).

- [ ] **Step 1: Escrever o teste que falha**

Acrescentar no fim de `V:\Claude\painel\tests\test_painel.py`:

```python
def test_links_da_vitrine_entram_na_lista(tmp_path):
    from painel import links_da_vitrine
    preparar(tmp_path)
    vit = tmp_path / "vitrine.json"
    vit.write_text(json.dumps({"perfil": {}, "videos": [{
        "slug": "kit", "youtube": "v1", "titulo": "Kit", "data": "2026-11-01", "views": 99, "destaque": False,
        "produtos": [{"nome": "Filtro", "url": "https://meli.la/ruim", "loja": "Mercado Livre", "grupo": ""},
                     {"nome": "Site", "url": "https://fifinemicrophone.com", "loja": "Site oficial", "grupo": ""}]}]}), "utf-8")
    usos = links_da_vitrine(str(vit))
    assert [u for u, _ in usos] == ["https://meli.la/ruim"]
    assert usos[0][1]["url"] == "https://tuti70.github.io/#kit" and usos[0][1]["canal"] == "vitrine"
    assert links_da_vitrine(None) == [] and links_da_vitrine(str(tmp_path / "nao.json")) == []

    e = montar_estado(tmp_path, {**CONFIG, "vitrine": str(vit)}, "2026-11-30", {"rodando": False})
    ruim = next(l for l in e["links"] if l["url"] == "https://meli.la/ruim")
    assert {v["canal"] for v in ruim["videos"]} == {"yt-a", "vitrine"}
```

- [ ] **Step 2: Rodar e ver falhar**

Run: `cd V:/Claude/painel && python -m pytest tests/test_painel.py -q`
Expected: FAIL com `ImportError: cannot import name 'links_da_vitrine'`

- [ ] **Step 3: Implementar em `painel.py`**

Logo depois da função `gravar_json`:

```python
def links_da_vitrine(caminho):
    """Produtos do link da bio (tuti70.github.io) no mesmo formato dos usos das descrições."""
    vit = ler_json(caminho, None) if caminho else None
    saida = []
    for v in (vit or {}).get("videos", []):
        for p in v.get("produtos", []):
            if links.loja(p.get("url", "")):
                saida.append((p["url"], {
                    "canal": "vitrine", "id": v["slug"], "titulo": f"Vitrine: {v['titulo']}",
                    "url": f"https://tuti70.github.io/#{v['slug']}", "views": v.get("views", 0), "cresc": 0,
                    "rotulo": p.get("nome", ""), "mal_escrito": False}))
    return saida
```

Em `montar_estado`, logo depois do `for c in config["canais"]:` que monta `usos` (antes de `lista = []`):

```python
    for url, uso in links_da_vitrine(config.get("vitrine")):
        usos.setdefault(url, []).append(uso)
```

Na atualização (o bloco que monta `urls` antes de `links.checar_todos`), logo depois do `for c in self.config["canais"]:`:

```python
            urls += [u for u, _ in links_da_vitrine(self.config.get("vitrine")) if u not in urls]
```

- [ ] **Step 4: `web/app.js`: link da vitrine abre a vitrine, não o Studio**

Trocar a linha 16:

```js
const linkStudio = (v) => `<a href="${studio(v.id)}" target="_blank" title="Abrir a edição no YouTube Studio">${esc(v.titulo)} <span class="seta">↗ Studio</span></a>`;
```

por:

```js
const linkStudio = (v) => v.canal === "vitrine"
  ? `<a href="${esc(v.url)}" target="_blank" title="Abrir na vitrine">${esc(v.titulo)} <span class="seta">↗ Vitrine</span></a>`
  : `<a href="${studio(v.id)}" target="_blank" title="Abrir a edição no YouTube Studio">${esc(v.titulo)} <span class="seta">↗ Studio</span></a>`;
```

- [ ] **Step 5: `config.json`**

Acrescentar a chave depois de `"porta": 8765,`:

```json
  "vitrine": "V:/Claude/link-otuti/vitrine.json",
```

- [ ] **Step 6: Rodar todos os testes do Painel**

Run: `cd V:/Claude/painel && python -m pytest tests -q`
Expected: todos PASS

- [ ] **Step 7: Conferir no navegador (sem reiniciar várias vezes: o YouTube bloqueia)**

Se o Painel já estiver aberto, fechar e abrir **uma vez** pelo atalho. Na aba Geral → Links, achar um link que esteja na vitrine e conferir que ele lista "Vitrine: ..." com "↗ Vitrine". **Não** clicar em checar links (isso é ele que pede).

- [ ] **Step 8: Commit**

```bash
cd V:/Claude/painel
git add painel.py web/app.js config.json tests/test_painel.py
git commit -m "Painel confere também os links da vitrine (tuti70.github.io)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
```

---

### Task 10: /publicar alimenta a vitrine + memória

**Files:**
- Modify: `C:\Users\otuti\.claude\skills\publicar\modelo-descricao.md`
- Modify: `C:\Users\otuti\.claude\skills\publicar\SKILL.md`
- Modify: `C:\Users\otuti\.claude\projects\v--\memory\project-link-otuti.md`

- [ ] **Step 1: Linha da vitrine no modelo de descrição**

Em `modelo-descricao.md`, trocar:

```
 LINKS DE COMPRA:
 <Produto> (Cód. <código>): [COLAR LINK]
```

por:

```
 LINKS DE COMPRA:
 🛒 Todos os produtos deste vídeo: https://tuti70.github.io/#<slug>
 <Produto> (Cód. <código>): [COLAR LINK]
```

- [ ] **Step 2: Passo novo na skill**

Em `SKILL.md`, na tabela "Onde fica cada coisa", acrescentar a linha:

```
| Vitrine (link da bio) | `V:\Claude\link-otuti` → https://tuti70.github.io (ver README.md da pasta) |
```

Em "## Fluxo", depois do item 5 (**Textos**), acrescentar:

```
5b. **Vitrine**: escolher o `<slug>` (curto, minúsculo, sem acento, com hífen, que não exista no `vitrine.json`) e já usar na linha "🛒 Todos os produtos" da descrição. Depois que ele **postar** o vídeo e abrir o Painel (pra pegar a descrição nova), seguir o "Vídeo novo" do `V:\Claude\link-otuti\README.md`: importar `--video <id> --slug <slug>` → destaques → checar → commit → push. Conferir `https://tuti70.github.io/#<slug>` no Chrome.
```

- [ ] **Step 3: Atualizar a memória**

Em `project-link-otuti.md`, trocar a frase `Status: spec escrito, aguardando ele revisar antes do plano.` por:

```
Status: no ar em https://tuti70.github.io. Vídeo novo = README da pasta (importar --video, destaques, checar, push), já está no /publicar. O Painel confere os links da vitrine (config.json "vitrine").
```

- [ ] **Step 4: Conferir**

Run: `grep -n "tuti70" "C:/Users/otuti/.claude/skills/publicar/SKILL.md" "C:/Users/otuti/.claude/skills/publicar/modelo-descricao.md"`
Expected: 3 linhas (tabela, passo 5b, modelo).

(Skills e memória não estão em git: sem commit.)

---

## Self-review (feito)

- **Cobertura do spec:** arquivos (T1–T7), formato e regras do JSON (T1 checar, T2 importar), página: topo / mais vistos / busca / blocos / link direto / erros (T4–T5), rotina de estreia (T6, T8), vídeo novo (T2 `--video`, T10), edição pelo GitHub (T7 README), `checar.py` com todas as travas (T1), Painel (T9), testes (T1–T5, T9). Pegou o Esquema: trava no T1.
- **Placeholders:** nenhum TBD; todo passo de código tem o código.
- **Nomes:** `loja_de`, `slugificar`, `extrair_produtos`, `estreia`, `adicionar`, `revisao_md`, `aplicar`, `links_da_vitrine`, `VitrineCore.*` batem entre as tasks.
