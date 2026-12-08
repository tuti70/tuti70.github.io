↩ [[Início]] · [[canal-otuti/README|Otuti]]

# 🔗 Link do Otuti: vitrine por vídeo

**Data:** 08/12/2026
**Endereço:** https://tuti70.github.io
**Pasta:** `V:\Claude\link-otuti` (repositório `tuti70/tuti70.github.io`, publicado pelo GitHub Pages)

---

## 🎯 Objetivo

Uma página própria pro **link da bio** do Otuti, focada em **vender pelos links de afiliado**.

- Vitrine **por vídeo**: quem viu um vídeo acha todos os produtos dele num lugar só
- Grátis (GitHub Pages), e o domínio próprio (`otuti.com.br`) fica pra depois
- Eu atualizo no dia a dia, e ele também consegue editar sozinho

---

## 🚫 Fora do escopo

- **Pegou o Esquema:** NÃO aparece. A separação dos canais continua valendo
- **Grupo de promo no Telegram:** fica pra depois, como mais um botão no topo
- **Contador de cliques:** os painéis de afiliado já contam
- **Domínio próprio:** fica pra depois, e dá pra trocar sem perder nada

---

## 📁 Arquivos

| Arquivo | Pra que serve |
|---|---|
| `index.html` | A página |
| `estilo.css` | Visual escuro estilo YouTube |
| `app.js` | Lê o `vitrine.json` e monta a página (topo, mais vistos, busca, vídeos) |
| `vitrine.json` | **Todo o conteúdo**: perfil, vídeos e produtos |
| `ferramentas/importar.py` | Estreia: puxa os produtos das descrições que o Painel já coletou (`V:\Claude\painel\dados\canais\yt-otuti.json`: 37 vídeos longos, já com a faxina). Também adiciona 1 vídeo novo (`--video`) |
| `ferramentas/vitrine_lib.py` | Peças comuns: lojas, slug, ler/gravar o JSON |
| `foto.jpg` | Foto do canal (cópia de `canal-otuti\inscreva-se-yt\avatar.jpg`) |
| `_config.yml` | Esconde do site as pastas internas (`docs`, `ferramentas`, `tests`) |
| `ferramentas/destaques.py` | Lê as views do Painel (`V:\Claude\painel\dados`) e marca o top 6 |
| `ferramentas/checar.py` | Trava a publicação se o `vitrine.json` tiver erro |
| `.gitignore` | Ignora `.superpowers/` (mockups da conversa) |

Só HTML, CSS e JS puro. **Sem build, sem framework.**

---

## 🗂️ Formato do `vitrine.json` (exemplo)

```json
{
  "perfil": {
    "nome": "Otuti",
    "frase": "carro, setup e tecnologia",
    "foto": "foto.jpg",
    "botoes": [
      { "rotulo": "YouTube",    "url": "https://www.youtube.com/@otuti" },
      { "rotulo": "TikTok",     "url": "https://www.tiktok.com/@uaieotuti" },
      { "rotulo": "Instagram",  "url": "https://www.instagram.com/otuti_70/" },
      { "rotulo": "Otuti Joga", "url": "https://www.youtube.com/@otutiJoga" },
      { "rotulo": "Seja membro","url": "https://www.youtube.com/channel/UCrlEoFms0QVAM_RB1rbHZbQ/join" },
      { "rotulo": "PIX",        "url": "https://livepix.gg/otuti" }
    ]
  },
  "videos": [
    {
      "slug": "lampada-elgin",
      "youtube": "PXVTfSVLZkQ",
      "titulo": "Lâmpada Elgin 30W",
      "data": "2024-05-10",
      "views": 12345,
      "destaque": false,
      "produtos": [
        { "nome": "Lâmpada Inteligente Elgin Color RGB 30W", "url": "https://amzn.to/4aWEy6L", "loja": "Amazon", "grupo": "" }
      ]
    }
  ]
}
```

**Regras:**

- `slug` = endereço do vídeo (`tuti70.github.io/#lampada-elgin`): minúsculo, sem acento, com hífen, **único**
- `loja` = `Mercado Livre`, `Amazon`, `AliExpress`, `Site oficial` ou `Leroy Merlin`. Aparece no botão ("Comprar na Amazon")
- `grupo` = seção da descrição (ex.: `MEU PC`, `MEU KIT FIFINE`). Vazio = sem título. Nos vídeos de setup, a lista fica separada por seção
- Capa = `https://i.ytimg.com/vi/<youtube>/mqdefault.jpg`, sem precisar subir imagem
- Produto **"saiu de linha"** (sem link) **não entra**
- `destaque` é preenchido pelo `destaques.py` (top 6 por views)
- Vídeos de parceria **FIFINE** mantêm o link do site oficial (pedido da marca)

---

## 📱 Como a página funciona

Feita primeiro pro **celular**, de cima pra baixo:

1. **Topo:** foto, nome, frase e os botões do perfil
2. **🔥 Mais vistos:** carrossel com os 6 destaques. Tocou, rola até o bloco do vídeo
3. **🔍 Busca:** filtra pelo título do vídeo **e** pelo nome do produto, sem diferenciar acento nem maiúscula
4. **Todos os vídeos:** do mais novo pro mais antigo. Cada bloco tem a capa, o título, o botão "Ver vídeo" e os produtos

**Link direto:** `tuti70.github.io/#<slug>` abre a página já rolada e com o bloco do vídeo **destacado**.

**Visual:** fundo `#0f0f0f`, blocos `#1f1f1f` e `#272727`, texto `#f1f1f1`, botão comprar vermelho `#cc0000`, fonte Roboto. É o mockup **A** aprovado.

**Links de compra** abrem em nova aba (`target="_blank" rel="noopener sponsored"`).

### Se algo der errado

- Capa não carregou → fundo cinza com o título
- `vitrine.json` não carregou ou está com erro → mensagem "Volte daqui a pouco" + botão pro canal. **Nunca fica em branco**
- Busca sem resultado → "Nada encontrado" + sugestão de limpar a busca

---

## 🔄 Rotina

### Estreia (uma vez)

1. `importar.py` lê as descrições do `yt-otuti.json` do Painel (até a linha "Seja membro") e pega cada linha `Nome: link` de loja. Pula a "Minha lista de produtos" e o que não é loja (Instagram, YouTube...)
2. Gera o `vitrine.json` + um **`revisao-estreia.md`** fácil de ler (vídeo → produtos → links)
3. **Ele revisa** e aprova
4. `destaques.py` → `checar.py` → criar o repositório `tuti70.github.io` → ligar o Pages
5. Primeiro `git push`: o Git Credential Manager abre o navegador e **ele mesmo faz o login**
6. Conferir a página no Chrome em tamanho de celular

### Vídeo novo

Quando ele pedir a revisão ou rodar o **/publicar**:

1. Adiciono o vídeo e os produtos no `vitrine.json`
2. `destaques.py` → `checar.py`
3. `git commit` + `git push`, e em ~1 minuto está no ar
4. A descrição ganha a linha: `🛒 Todos os produtos: https://tuti70.github.io/#<slug>`

A skill **/publicar** ganha esses passos.

### Ele editando sozinho

No site do GitHub: abre o `vitrine.json` → **lápis** → muda → **Commit changes**. Publica sozinho.

---

## ✅ O que o `checar.py` trava

- JSON inválido
- `slug` repetido ou fora do padrão
- Produto sem `nome`, sem `url` ou com `url` que não começa com `https://`
- `loja` fora da lista
- Qualquer menção a **pegouoesquema** / **Pegou o Esquema**
- Link do Mercado Livre internacional (importação)

---

## 🔍 Painel do Criador

O `links.py` do [[painel/README|Painel]] passa a ler também os links do `vitrine.json`. Link quebrado na vitrine aparece na aba Links, junto com os das descrições.

---

## 🧪 Testes

- `checar.py` com um JSON bom e um JSON com cada erro da lista acima
- `importar.py` testado com descrições de exemplo e depois com o `yt-otuti.json` real (conferir a contagem de vídeos e produtos)
- `app.js`: busca com e sem acento, link `#slug` que existe e que não existe, JSON quebrado
- Conferência visual no Chrome (celular 390 px e computador)

---

## 🔜 Depois

- Domínio `otuti.com.br` (~R$ 40/ano)
- Botão do grupo de promo no Telegram
