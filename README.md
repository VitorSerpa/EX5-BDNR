# EX5 - BDNR · Mercado Livre no Neo4j (AuraDB)

Porte da aplicação do Mercado Livre (EX1) para o **Neo4j AuraDB**, modelando os
dados como **grafo**.

## Modelo de grafo

```
(:Usuario)-[:FEZ]->(:Compra)-[:REFERE]->(:Produto)-[:VENDIDO_POR]->(:Vendedor)
```

| Nó       | Propriedades                          |
|----------|---------------------------------------|
| Usuario  | id, nome, email, cpf                  |
| Vendedor | id, nome, email, cpf, loja            |
| Produto  | id, nome, descricao, preco            |
| Compra   | id, preco_compra, data                |

## Operações (CRUD completo em todas as coleções)

Cada entidade tem `create`, `read` (search), `update` e `delete`:
Usuário, Vendedor, Produto e Compra.

## Configuração

1. Crie uma conta gratuita em https://neo4j.com e uma instância **AuraDB Free**.
2. Ao criar, baixe/anote as credenciais (URI, usuário `neo4j` e a senha gerada).
3. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```

4. Informe as credenciais por variáveis de ambiente (ou edite os padrões em
   `app.py`):

   ```powershell
   $env:NEO4J_URI      = "neo4j+s://XXXXXXXX.databases.neo4j.io"
   $env:NEO4J_USER     = "neo4j"
   $env:NEO4J_PASSWORD = "sua-senha"
   ```

## Execução

```bash
python app.py
```

Menu: 1-Usuário · 2-Vendedor · 3-Produto · 4-Compra · S-Sair, cada um com
1-Create · 2-Read · 3-Update · 4-Delete.
