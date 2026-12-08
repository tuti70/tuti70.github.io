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
    // o YouTube devolve uma imagem cinza de 120 px quando a capa não existe
    if (ev.type === "load" && img.naturalWidth > 120) return;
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
    document.addEventListener("load", capaQuebrada, true);
    $("#busca").addEventListener("input", (e) => mostrarLista(e.target.value));
    mostrarLista("");
    window.addEventListener("hashchange", () => irPara(location.hash));
    if (location.hash) irPara(location.hash);
  }

  iniciar();
})();
