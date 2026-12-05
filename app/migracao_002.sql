-- Ajustes da primeira rodada de validação.
ALTER TABLE produto ADD COLUMN categoria TEXT;
ALTER TABLE movimentacao_caderneta ADD COLUMN forma_pagamento TEXT
    CHECK (forma_pagamento IN ('dinheiro', 'pix', 'debito', 'credito'));
