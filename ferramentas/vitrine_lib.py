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
                   "um", "uma", "pra", "para", "com", "que", "isso", "meu", "minha", "eu"}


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
