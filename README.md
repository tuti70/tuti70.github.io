↩ [[Início]] · [[canal-otuti/README|Otuti]] · [[2026-12-08-link-otuti-design|Desenho]]

# 🔗 Link do Otuti

**No ar:** https://tuti70.github.io

Vitrine dos produtos de cada vídeo do Otuti.
Tudo o que aparece na página vem do arquivo **`vitrine.json`**.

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
