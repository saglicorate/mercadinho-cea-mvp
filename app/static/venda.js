// Mostra o resumo antes da confirmação. O servidor valida e calcula novamente.
const form = document.getElementById("form-venda");
const resumo = document.getElementById("resumo");
const textoInicial = resumo.textContent;
const reais = (centavos) =>
  (centavos / 100).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });

function atualizar() {
  const cliente = form.cliente.selectedOptions[0].dataset;
  const produto = form.produto.selectedOptions[0].dataset;
  document.getElementById("aviso-vencido").hidden = !produto.vencido;
  const texto = form.quantidade.value.trim();
  const quantidade = Number(texto);
  if (!cliente.saldo || !produto.preco || !/^\d+$/.test(texto) || quantidade < 1
      || quantidade > Number(produto.estoque)) {
    resumo.textContent = textoInicial;
    return;
  }
  const total = quantidade * Number(produto.preco);
  resumo.textContent = `Total: ${reais(total)} | Novo saldo: ${reais(Number(cliente.saldo) + total)}`
    + ` | Estoque depois: ${Number(produto.estoque) - quantidade}`;
}

form.addEventListener("input", atualizar);
// Evita registrar duas vezes com um toque duplo.
form.addEventListener("submit", () => { form.querySelector("button").disabled = true; });
window.addEventListener("pageshow", () => {
  form.querySelector("button").disabled = false;
  atualizar();
});
