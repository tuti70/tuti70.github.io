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

const L = [
  { slug: "a", titulo: "A", data: "2026-01-01", views: 1, produtos: [
    { nome: "Cabo", loja: "Mercado Livre", grupo: "" }, { nome: "Mouse", loja: "Amazon", grupo: "SETUP" }] },
  { slug: "b", titulo: "B", data: "2026-01-02", views: 1, produtos: [{ nome: "Dashcam", loja: "AliExpress", grupo: "" }] },
];

test("filtrarLoja deixa só os vídeos e produtos daquela loja", () => {
  const r = C.filtrarLoja(L, "Amazon");
  assert.deepEqual(r.map((v) => v.slug), ["a"]);
  assert.deepEqual(r[0].produtos.map((p) => p.nome), ["Mouse"]);
  assert.equal(L[0].produtos.length, 2, "não mexe no original");
  assert.equal(C.filtrarLoja(L, "").length, 2);
  assert.equal(C.filtrarLoja(L, null), L);
});

test("contarLojas conta produtos por loja, mais usada primeiro", () => {
  assert.deepEqual(C.contarLojas(L), [["Mercado Livre", 1], ["Amazon", 1], ["AliExpress", 1]]);
  assert.deepEqual(C.contarLojas([...L, L[0]])[0], ["Mercado Livre", 2]);
});

test("lojasDoVideo lista as lojas sem repetir, na ordem", () => {
  assert.deepEqual(C.lojasDoVideo(L[0]), ["Mercado Livre", "Amazon"]);
  assert.deepEqual(C.lojasDoVideo({ produtos: [] }), []);
});

test("classeLoja vira nome curto pra cor do botão", () => {
  assert.equal(C.classeLoja("Mercado Livre"), "ml");
  assert.equal(C.classeLoja("Amazon"), "amazon");
  assert.equal(C.classeLoja("AliExpress"), "ali");
  assert.equal(C.classeLoja("Leroy Merlin"), "outra");
});
