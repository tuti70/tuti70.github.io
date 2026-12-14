↩ [[Início]] · [[canal-otuti/README|Otuti]] · [[2026-12-08-link-otuti-design|Desenho]]

# 🔗 Link do Otuti

**No ar:** https://tuti70.github.io

Vitrine dos produtos de cada vídeo do Otuti.
Tudo o que aparece na página vem do arquivo **`vitrine.json`**.

---

## 📨 Mandar o link de um vídeo pra alguém

Exemplo: https://tuti70.github.io/#pistoes-capo-208

- Abre a página já **no vídeo**, aberto, com borda amarela: produtos + botão "Assistir o vídeo"
- **Não sabe o nome do vídeo?** Abre a página, toca no vídeo e copia o endereço lá em cima: ele já vira o `#nome` sozinho

---

## ✏️ Trocar um link sozinho (pelo site do GitHub)

1. Abre https://github.com/tuti70/tuti70.github.io/blob/main/vitrine.json
2. Clica no **lápis** (Edit), em cima à direita
3. Acha o produto (**Ctrl+F**) e troca só o link entre as aspas
4. Clica em **Commit changes** e confirma
5. Em **1 minuto** a página atualiza

⚠️ Não apague vírgula nem aspas. Se a página mostrar "Volte daqui a pouco", foi isso: me chama que eu arrumo.

⚠️ Não troque o **slug** de um vídeo que já saiu: ele está nas descrições do YouTube.

---

## 🏷️ Versões

| Versão | Data | Como era |
|---|---|---|
| **v2.1** | 14/12/2026 | "Assistir o vídeo" virou botão vermelho do YouTube; no PC a página fica ~20% maior (no celular igual) |
| v2.0 | 13/12/2026 | Estilo Linktree, escuro e moderno: foto desfocada no topo, vídeo novo em destaque, Meus indicados (ML, Amazon, AliExpress), vídeos em linhas que abrem |
| v1.0 | 08/12/2026 | Primeira vitrine, visual do YouTube (cartões grandes por vídeo) |

Pra voltar a uma versão antiga, é só me pedir: "volta o link pra v1".

Ver as versões no GitHub: https://github.com/tuti70/tuti70.github.io/tags

---

## 🛍️ Topo da página (no `vitrine.json`, em `perfil`)

- `botoes`: YouTube, TikTok e Instagram viram ícones redondos. Os outros viram botões grandes. `sub` é a frase pequena embaixo do botão.
- `lojas`: os blocos de "Meus indicados". Com `url`, abre a loja. Sem `url`, o bloco mostra na página os produtos daquela loja (é assim no AliExpress).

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
