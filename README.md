# Mercadinho CEA - MVP

![CI](https://github.com/saglicorate/mercadinho-cea-mvp/actions/workflows/ci.yml/badge.svg)

Aplicação web responsiva para controle de estoque, validade e vendas a prazo
em um pequeno comércio. Projeto acadêmico de Projeto de Software (ODS 12).

## Situação
- [x] Estrutura, banco de dados e autenticação
- [x] Cadastro de produtos e clientes (RF01, RF02)
- [x] Venda a prazo e pagamentos (RF03, RF04)
- [x] Alertas de estoque e validade (RF05)
- [ ] Lista de reposição (RF06, desejável)

## Como executar (macOS/Linux)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
flask --app app init-db
flask --app app create-user
SESSION_COOKIE_SECURE=0 flask --app app run
```
`SESSION_COOKIE_SECURE=0` serve apenas para uso local sem HTTPS.
As variáveis disponíveis estão em `.env.example`.

## Atualização de um banco existente
Execute `flask --app app init-db`; os dados são mantidos.

## Ajustes da primeira rodada de validação
- Categoria e edição de produtos, com filtro na lista
- Lista dos produtos mais vendidos a prazo
- Aviso de produto vencido na venda, sem bloqueá-la
- Registro da forma de pagamento no recebimento da caderneta
- Textos curtos de orientação nas telas

## Testes
```bash
python -m pytest
# com relatório de cobertura
python -m pytest -v --cov=app --cov-branch --cov-report=term-missing
```
A integração contínua (GitHub Actions) instala as dependências, verifica o build
e executa os testes a cada Pull Request e a cada atualização da `main`.

## Estrutura
- `app/templates`, `app/static`: telas
- `app/validacao.py`, `app/caderneta.py`, `app/alertas.py`: regras de negócio
- `app/db.py`, `app/repositorio.py`, `app/schema.sql`: persistência
- `tests/`: testes unitários e de integração
