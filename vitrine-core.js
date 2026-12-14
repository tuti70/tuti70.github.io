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
    return String(texto ?? "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().trim();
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

  function filtrarLoja(videos, loja) {
    if (!loja) return videos;
    return videos
      .map((v) => ({ ...v, produtos: v.produtos.filter((p) => p.loja === loja) }))
      .filter((v) => v.produtos.length);
  }

  function contarLojas(videos) {
    const n = new Map();
    for (const v of videos) for (const p of v.produtos) n.set(p.loja, (n.get(p.loja) || 0) + 1);
    return [...n].sort((a, b) => b[1] - a[1]);
  }

  function lojasDoVideo(v) {
    return [...new Set(v.produtos.map((p) => p.loja))];
  }

  const CLASSE = { "Mercado Livre": "ml", "Amazon": "amazon", "AliExpress": "ali" };
  function classeLoja(loja) {
    return CLASSE[loja] || "outra";
  }

  const api = { normalizar, filtrar, ordenar, destaques, acharSlug, textoBotao, capa, agrupar,
    filtrarLoja, contarLojas, lojasDoVideo, classeLoja };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else raiz.VitrineCore = api;
})(typeof window !== "undefined" ? window : globalThis);
