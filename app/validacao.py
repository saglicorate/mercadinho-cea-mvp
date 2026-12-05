"""Regras de validação dos cadastros (RF01, RF02), independentes das telas."""
import re
from datetime import date
from decimal import Decimal

LIMITE_NOME = 100
LIMITE_INTEIRO = 1_000_000


def _validar_nome(texto, erros):
    nome = texto.strip()
    if not nome:
        erros["nome"] = "Informe o nome."
    elif len(nome) > LIMITE_NOME:
        erros["nome"] = f"Use até {LIMITE_NOME} caracteres."
    elif "<" in nome or ">" in nome:
        erros["nome"] = "Remova os símbolos < e > do nome."
    return nome


def _preco_em_centavos(texto):
    texto = texto.strip()
    if not re.fullmatch(r"[0-9]{1,7}([.,][0-9]{1,2})?", texto):
        return None
    centavos = int(Decimal(texto.replace(",", ".")) * 100)
    return centavos if centavos > 0 else None


def _inteiro(texto):
    texto = texto.strip()
    if not re.fullmatch(r"[0-9]{1,7}", texto):
        return None
    valor = int(texto)
    return valor if valor <= LIMITE_INTEIRO else None


def validar_produto(form):
    erros = {}
    dados = {"nome": _validar_nome(form.get("nome", ""), erros)}

    dados["preco_centavos"] = _preco_em_centavos(form.get("preco", ""))
    if dados["preco_centavos"] is None:
        erros["preco"] = "Informe um preço maior que zero, por exemplo 5,50."

    for campo in ("quantidade_estoque", "estoque_minimo"):
        dados[campo] = _inteiro(form.get(campo, ""))
        if dados[campo] is None:
            erros[campo] = f"Informe um número inteiro de 0 a {LIMITE_INTEIRO}."

    validade = form.get("data_validade", "").strip()
    dados["data_validade"] = None
    if validade:
        try:
            dados["data_validade"] = date.fromisoformat(validade).isoformat()
        except ValueError:
            erros["data_validade"] = "Informe uma data válida."
    elif form.get("perecivel"):
        erros["data_validade"] = "Informe a validade do produto perecível."
    return dados, erros


def validar_cliente(form):
    erros = {}
    dados = {"nome": _validar_nome(form.get("nome", ""), erros)}
    telefone = form.get("telefone_contato", "").strip()
    if telefone and not re.fullmatch(r"[0-9 ()+-]{8,20}", telefone):
        erros["telefone_contato"] = "Use de 8 a 20 caracteres: números, espaços, ( ) + ou -."
    dados["telefone_contato"] = telefone or None
    return dados, erros
