from datetime import date


def formatar_reais(centavos):
    texto = f"{centavos / 100:,.2f}"
    return "R$ " + texto.translate(str.maketrans(",.", ".,"))


def formatar_data(iso):
    return date.fromisoformat(iso).strftime("%d/%m/%Y") if iso else "Não informada"
