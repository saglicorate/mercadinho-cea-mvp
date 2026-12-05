CREATE TABLE IF NOT EXISTS usuario (
    id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_login TEXT NOT NULL UNIQUE,
    senha_hash TEXT NOT NULL,
    versao_sessao INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS produto (
    id_produto INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL CHECK (length(trim(nome)) > 0),
    preco_centavos INTEGER NOT NULL CHECK (preco_centavos > 0),
    quantidade_estoque INTEGER NOT NULL CHECK (quantidade_estoque >= 0),
    estoque_minimo INTEGER NOT NULL CHECK (estoque_minimo >= 0),
    data_validade TEXT,
    status TEXT NOT NULL DEFAULT 'ativo' CHECK (status IN ('ativo', 'inativo'))
);

CREATE TABLE IF NOT EXISTS cliente (
    id_cliente INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL CHECK (length(trim(nome)) > 0),
    telefone_contato TEXT,
    saldo_devedor_centavos INTEGER NOT NULL DEFAULT 0 CHECK (saldo_devedor_centavos >= 0),
    status TEXT NOT NULL DEFAULT 'ativo' CHECK (status IN ('ativo', 'inativo'))
);

CREATE TABLE IF NOT EXISTS movimentacao_caderneta (
    id_movimentacao INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cliente INTEGER NOT NULL REFERENCES cliente (id_cliente),
    id_produto INTEGER REFERENCES produto (id_produto),
    tipo_movimentacao TEXT NOT NULL CHECK (tipo_movimentacao IN ('venda_prazo', 'pagamento')),
    quantidade INTEGER,
    valor_total_centavos INTEGER NOT NULL CHECK (valor_total_centavos > 0),
    data_movimentacao TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (
        (tipo_movimentacao = 'venda_prazo' AND id_produto IS NOT NULL
            AND quantidade IS NOT NULL AND quantidade > 0)
        OR (tipo_movimentacao = 'pagamento' AND id_produto IS NULL AND quantidade IS NULL)
    )
);
