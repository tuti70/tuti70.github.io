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

  const api = { normalizar, filtrar, ordenar, destaques, acharSlug, textoBotao, capa, agrupar };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else raiz.VitrineCore = api;
})(typeof window !== "undefined" ? window : globalThis);
