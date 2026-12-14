/* Monta a página a partir do vitrine.json. Funções puras ficam no vitrine-core.js. */
(function () {
  const C = window.VitrineCore;
  const $ = (s) => document.querySelector(s);
  const esc = (t) => String(t ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const youtube = (id) => `https://youtu.be/${encodeURIComponent(id)}`;
  const externo = 'target="_blank" rel="noopener"';

  const SVG = (corpo, extra = 'fill="currentColor"') => `<svg viewBox="0 0 24 24" ${extra} aria-hidden="true">${corpo}</svg>`;
  const TRACO = 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"';
  const ICONE = {
    YouTube: SVG('<path d="M21.6 7.2a2.6 2.6 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4a2.6 2.6 0 0 0-1.8 1.8A27 27 0 0 0 2 12a27 27 0 0 0 .4 4.8 2.6 2.6 0 0 0 1.8 1.8c1.6.4 7.8.4 7.8.4s6.2 0 7.8-.4a2.6 2.6 0 0 0 1.8-1.8A27 27 0 0 0 22 12a27 27 0 0 0-.4-4.8zM10 15V9l5.2 3z"/>'),
    TikTok: SVG('<path d="M16.5 3c.3 2.2 1.7 3.6 3.9 3.8v3a7 7 0 0 1-3.9-1.2v6.1A5.8 5.8 0 1 1 10.7 9v3.1a2.8 2.8 0 1 0 2.8 2.8V3z"/>'),
    Instagram: SVG('<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1.2" fill="currentColor" stroke="none"/>', TRACO),
    "Otuti Joga": SVG('<path d="M7 8h10a5 5 0 0 1 4.9 6l-.6 3a2.5 2.5 0 0 1-4.3 1.1L15 16H9l-2 2.1A2.5 2.5 0 0 1 2.7 17l-.6-3A5 5 0 0 1 7 8z"/><path d="M8 11v3M6.5 12.5h3"/><circle cx="15.5" cy="11.5" r=".8" fill="currentColor"/><circle cx="17.5" cy="13.5" r=".8" fill="currentColor"/>', TRACO),
    "Seja membro": SVG('<path d="M12 20.5s-7.6-4.5-9.4-9.1C1.3 8 3.5 4.8 6.9 4.8c2.1 0 3.9 1.2 5.1 3 1.2-1.8 3-3 5.1-3 3.4 0 5.6 3.2 4.3 6.6-1.8 4.6-9.4 9.1-9.4 9.1z"/>'),
    PIX: SVG('<path d="M12 2.5 21.5 12 12 21.5 2.5 12z"/><path d="M8.5 12h7"/>', TRACO),
    link: SVG('<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>', TRACO),
    sacola: SVG('<path d="M5 8h14l-1 12.5H6z"/><path d="M9 10V7a3 3 0 0 1 6 0v3"/>', TRACO),
  };
  const REDES = ["YouTube", "TikTok", "Instagram"];
  const NA_LOJA = { "Mercado Livre": "no ML", "Amazon": "na Amazon", "AliExpress": "no AliExpress",
    "Site oficial": "no site oficial", "Leroy Merlin": "na Leroy" };

  let VIDEOS = [];
  let LOJA = "";

  // ---------- topo ----------
  function htmlTopo(p) {
    const redes = (p.botoes || []).filter((b) => REDES.includes(b.rotulo)).map((b) =>
      `<a class="rede" href="${esc(b.url)}" ${externo} aria-label="${esc(b.rotulo)}">${ICONE[b.rotulo]}</a>`).join("");
    return `<img class="foto" src="${esc(p.foto)}" alt="Desenho do Otuti na garagem">
      <h1 class="nome">${esc(p.nome)}</h1>
      <p class="frase">${esc(p.frase)}</p>
      ${redes ? `<nav class="redes" aria-label="Redes sociais">${redes}</nav>` : ""}`;
  }

  function htmlBotoes(p, novo) {
    const grande = `https://i.ytimg.com/vi/${encodeURIComponent(novo?.youtube || "")}/maxresdefault.jpg`;
    const fixo = novo ? `<a class="botao novo" href="#${esc(novo.slug)}">
        <span class="capa-grande"><img src="${grande}" data-reserva="${C.capa(novo.youtube)}" alt=""><span class="selo">Vídeo novo</span></span>
        <span class="texto"><span><b>${esc(novo.titulo)}</b><small>Ver os produtos do vídeo</small></span>
          <span class="seta-dir" aria-hidden="true"></span></span></a>` : "";
    return fixo + (p.botoes || []).filter((b) => !REDES.includes(b.rotulo)).map((b) =>
      `<a class="botao" href="${esc(b.url)}" ${externo}>
        <span class="ic">${ICONE[b.rotulo] || ICONE.link}</span>
        <span><b>${esc(b.rotulo)}</b>${b.sub ? `<small>${esc(b.sub)}</small>` : ""}</span></a>`).join("");
  }

  function htmlLojas(p, contagem) {
    return (p.lojas || []).map((l) => {
      const n = contagem.get(l.loja) || 0;
      const classe = `loja ${C.classeLoja(l.loja)}`;
      if (l.url) {
        return `<a class="${classe}" href="${esc(l.url)}" target="_blank" rel="noopener sponsored">
          <span class="ic">${ICONE.sacola}</span><b>${esc(l.loja)}</b><small>${esc(l.rotulo || "Abrir")}</small></a>`;
      }
      // loja sem página de afiliado: o bloco mostra aqui mesmo os produtos dela
      return `<button type="button" class="${classe}" data-loja="${esc(l.loja)}" aria-pressed="false">
        <span class="ic">${ICONE.sacola}</span><b>${esc(l.loja)}</b><small>${n} produtos aqui</small></button>`;
    }).join("");
  }

  // ---------- lista de vídeos ----------
  function htmlFiltros(contagem) {
    const botao = (loja, rotulo, n) => `<button type="button" data-filtro="${esc(loja)}" aria-pressed="${loja === LOJA}">
      ${esc(rotulo)}${n != null ? `<span class="n">${n}</span>` : ""}</button>`;
    return botao("", "Todas as lojas") + contagem.map(([loja, n]) => botao(loja, loja, n)).join("");
  }

  function ondeComprar(v) {
    const lojas = C.lojasDoVideo(v).map((l) => NA_LOJA[l] || l);
    const texto = lojas.length > 1 ? `${lojas.slice(0, -1).join(", ")} e ${lojas[lojas.length - 1]}` : lojas[0] || "";
    const n = v.produtos.length;
    return `${n} ${n === 1 ? "produto" : "produtos"} ${texto}`;
  }

  function htmlProduto(p) {
    return `<a class="produto" href="${esc(p.url)}" target="_blank" rel="noopener sponsored">
      <span>${esc(p.nome)}</span><b class="chip ${C.classeLoja(p.loja)}">${esc(C.textoBotao(p.loja))}</b></a>`;
  }

  function htmlVideo(v, aberto) {
    const produtos = C.agrupar(v.produtos).map((g) =>
      (g.grupo ? `<p class="grupo">${esc(g.grupo)}</p>` : "") + g.itens.map(htmlProduto).join("")).join("");
    return `<details class="video" id="${esc(v.slug)}"${aberto ? " open" : ""}>
      <summary>
        <img class="mini" src="${C.capa(v.youtube)}" alt="" loading="lazy">
        <span class="info"><b>${esc(v.titulo)}</b><small>${esc(ondeComprar(v))}</small></span>
        <span class="seta" aria-hidden="true"></span>
      </summary>
      <div class="corpo">${produtos}
        <a class="assistir" href="${youtube(v.youtube)}" ${externo}>
          <span class="play">${ICONE.YouTube}</span>
          <span><b>Assistir o vídeo</b><small>Abre no YouTube</small></span>
          <span class="seta-dir" aria-hidden="true"></span></a></div>
    </details>`;
  }

  function mostrarLista() {
    const termo = $("#busca").value;
    const achados = C.filtrar(C.filtrarLoja(VIDEOS, LOJA), termo);
    const abrir = Boolean(LOJA || termo.trim());   // lista filtrada fica curta: já mostra os links
    $("#lista").innerHTML = achados.length
      ? achados.map((v) => htmlVideo(v, abrir)).join("")
      : `<div class="aviso"><p>Nenhum vídeo com "${esc(termo)}"${LOJA ? ` ${esc(NA_LOJA[LOJA] || LOJA)}` : ""}.</p>
          <button type="button" id="limpar">Limpar busca</button></div>`;
    const limpar = $("#limpar");
    if (limpar) limpar.onclick = () => { $("#busca").value = ""; escolherLoja(""); };
  }

  function escolherLoja(loja) {
    LOJA = loja;
    document.querySelectorAll("[data-filtro]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.filtro === loja)));
    document.querySelectorAll(".loja[data-loja]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.loja === loja)));
    mostrarLista();
  }

  function irPara(hash) {
    const v = C.acharSlug(VIDEOS, hash);
    if (!v) return;
    if (!document.getElementById(v.slug)) { $("#busca").value = ""; escolherLoja(""); }
    const el = document.getElementById(v.slug);
    document.querySelectorAll(".video.alvo").forEach((x) => x.classList.remove("alvo"));
    el.open = true;
    el.classList.add("alvo");
    el.scrollIntoView({ block: "start" });
  }

  function capaQuebrada(ev) {
    const img = ev.target;
    if (img.tagName !== "IMG" || img.classList.contains("foto")) return;
    // o YouTube devolve uma imagem cinza de 120 px quando a capa não existe
    if (ev.type === "load" && img.naturalWidth > 120) return;
    if (img.dataset.reserva) {   // capa grande ainda não existe: usa a média
      img.src = img.dataset.reserva;
      delete img.dataset.reserva;
      return;
    }
    img.style.visibility = "hidden";
  }

  function mostrarErro() {
    $("#erro").hidden = false;
    $("#videos").hidden = true;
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
    const perfil = dados.perfil || {};
    VIDEOS = C.ordenar(dados.videos);
    const contagem = C.contarLojas(VIDEOS);

    $("#topo").innerHTML = htmlTopo(perfil);
    if (perfil.foto) $("#fundo-img").style.backgroundImage = `url("${encodeURI(perfil.foto)}")`;
    $("#botoes").innerHTML = htmlBotoes(perfil, VIDEOS[0]);
    if ((perfil.lojas || []).length) {
      $("#lojas").innerHTML = htmlLojas(perfil, new Map(contagem));
      $("#secao-lojas").hidden = false;
    }
    const top = C.destaques(VIDEOS);
    if (top.length) {
      $("#destaques").innerHTML = top.map((v) =>
        `<a href="#${esc(v.slug)}"><img src="${C.capa(v.youtube)}" alt="" loading="lazy"><span>${esc(v.titulo)}</span></a>`).join("");
      $("#secao-destaques").hidden = false;
    }
    $("#filtros").innerHTML = htmlFiltros(contagem);

    document.addEventListener("error", capaQuebrada, true);
    document.addEventListener("load", capaQuebrada, true);
    $("#busca").addEventListener("input", mostrarLista);
    $("#filtros").addEventListener("click", (e) => {
      const b = e.target.closest("[data-filtro]");
      if (b) escolherLoja(b.dataset.filtro);
    });
    $("#lojas").addEventListener("click", (e) => {
      const b = e.target.closest(".loja[data-loja]");
      if (!b) return;
      escolherLoja(LOJA === b.dataset.loja ? "" : b.dataset.loja);
      if (LOJA) $("#videos").scrollIntoView({ block: "start" });
    });
    // abrir um vídeo deixa o endereço com #nome, pra copiar e mandar pra alguém
    $("#lista").addEventListener("click", (e) => {
      const d = e.target.closest("summary")?.parentElement;
      if (d && !d.open) history.replaceState(null, "", `#${d.id}`);
    });
    // atalhos (#nome) funcionam mesmo se o endereço já estiver nesse vídeo
    document.addEventListener("click", (e) => {
      const a = e.target.closest('a[href^="#"]');
      if (!a || a.getAttribute("href").length < 2) return;
      e.preventDefault();
      history.replaceState(null, "", a.getAttribute("href"));
      irPara(a.getAttribute("href"));
    });

    mostrarLista();
    window.addEventListener("hashchange", () => irPara(location.hash));
    if (location.hash) irPara(location.hash);
  }

  iniciar();
})();
