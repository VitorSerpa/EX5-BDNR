import os
from datetime import datetime

from neo4j import GraphDatabase

NEO4J_URI = os.environ.get("NEO4J_URI", "neo4j+s://XXXXXXXX.databases.neo4j.io")
NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.environ.get("NEO4J_PASSWORD", "COLOQUE_SUA_SENHA_AQUI")

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
driver.verify_connectivity()
print("Conectado ao Neo4j AuraDB")


def run(cypher, **params):
    with driver.session() as sessao:
        return list(sessao.run(cypher, **params))


def preparar_esquema():
    for label in ("Usuario", "Vendedor", "Produto", "Compra"):
        run(
            f"CREATE CONSTRAINT {label.lower()}_id IF NOT EXISTS "
            f"FOR (n:{label}) REQUIRE n.id IS UNIQUE"
        )


def proximo_id(label):
    rec = run(f"MATCH (n:{label}) RETURN coalesce(max(n.id), 0) + 1 AS prox")
    return rec[0]["prox"]


def formatar_data(valor):
    if valor is None:
        return "-"
    return valor.to_native().strftime("%d/%m/%Y %H:%M")


def montar_set(prefixo, campos):
    partes = [f"{prefixo}.{c} = ${c}" for c in campos]
    return ", ".join(partes)


# Usuário
def create_usuario():
    id = proximo_id("Usuario")
    nome = input("Nome: ")
    email = input("Email: ")
    cpf = input("CPF: ")
    run(
        "CREATE (:Usuario {id:$id, nome:$nome, email:$email, cpf:$cpf})",
        id=id, nome=nome, email=email, cpf=cpf,
    )
    print("Inserido com id:", id)


def read_usuario():
    entrada = input("ID para buscar (Enter para listar todos): ")
    if entrada:
        rows = run("MATCH (u:Usuario {id:$id}) RETURN u", id=int(entrada))
    else:
        rows = run("MATCH (u:Usuario) RETURN u ORDER BY u.nome")
    for r in rows:
        u = r["u"]
        print(f"[{u['id']}] {u['nome']} | {u['email']} | CPF: {u['cpf']}")


def update_usuario():
    id = int(input("ID do usuário: "))
    if not run("MATCH (u:Usuario {id:$id}) RETURN u", id=id):
        print("Usuário não encontrado")
        return

    novos = {}
    nome = input("Novo nome (Enter para manter): ")
    email = input("Novo email (Enter para manter): ")
    cpf = input("Novo CPF (Enter para manter): ")
    if nome:
        novos["nome"] = nome
    if email:
        novos["email"] = email
    if cpf:
        novos["cpf"] = cpf

    if not novos:
        print("Nenhuma alteração realizada")
        return

    run(
        f"MATCH (u:Usuario {{id:$id}}) SET {montar_set('u', novos)}",
        id=id, **novos,
    )
    print("Atualizado com sucesso")


def delete_usuario():
    id = int(input("ID do usuário: "))
    res = run(
        "MATCH (u:Usuario {id:$id}) DETACH DELETE u RETURN count(u) AS n", id=id
    )
    print("Deletado:", res[0]["n"])


# Vendedor
def create_vendedor():
    id = proximo_id("Vendedor")
    nome = input("Nome: ")
    email = input("Email: ")
    cpf = input("CPF: ")
    loja = input("Nome da loja: ")
    run(
        "CREATE (:Vendedor {id:$id, nome:$nome, email:$email, cpf:$cpf, loja:$loja})",
        id=id, nome=nome, email=email, cpf=cpf, loja=loja,
    )
    print("Inserido com id:", id)


def read_vendedor():
    entrada = input("ID para buscar (Enter para listar todos): ")
    if entrada:
        rows = run("MATCH (v:Vendedor {id:$id}) RETURN v", id=int(entrada))
    else:
        rows = run("MATCH (v:Vendedor) RETURN v ORDER BY v.nome")
    for r in rows:
        v = r["v"]
        print(f"[{v['id']}] {v['nome']} | Loja: {v['loja']} | {v['email']} | CPF: {v['cpf']}")


def update_vendedor():
    id = int(input("ID do vendedor: "))
    if not run("MATCH (v:Vendedor {id:$id}) RETURN v", id=id):
        print("Vendedor não encontrado")
        return

    novos = {}
    nome = input("Novo nome (Enter para manter): ")
    email = input("Novo email (Enter para manter): ")
    cpf = input("Novo CPF (Enter para manter): ")
    loja = input("Nova loja (Enter para manter): ")
    if nome:
        novos["nome"] = nome
    if email:
        novos["email"] = email
    if cpf:
        novos["cpf"] = cpf
    if loja:
        novos["loja"] = loja

    if not novos:
        print("Nenhuma alteração realizada")
        return

    run(
        f"MATCH (v:Vendedor {{id:$id}}) SET {montar_set('v', novos)}",
        id=id, **novos,
    )
    print("Atualizado com sucesso")


def delete_vendedor():
    id = int(input("ID do vendedor: "))
    res = run(
        "MATCH (v:Vendedor {id:$id}) DETACH DELETE v RETURN count(v) AS n", id=id
    )
    print("Deletado:", res[0]["n"])


# Produto
def list_vendedores():
    for r in run("MATCH (v:Vendedor) RETURN v.id AS id, v.nome AS nome"):
        print(r["id"], r["nome"])


def create_produto():
    id = proximo_id("Produto")
    nome = input("Nome do produto: ")
    descricao = input("Descrição: ")
    preco = float(input("Preço: "))

    id_vendedor = int(input("ID vendedor (-1 listar): "))
    if id_vendedor == -1:
        list_vendedores()
        id_vendedor = int(input("ID vendedor: "))

    if not run("MATCH (v:Vendedor {id:$id}) RETURN v", id=id_vendedor):
        print("Vendedor não encontrado")
        return

    run(
        """
        MATCH (v:Vendedor {id:$idv})
        CREATE (p:Produto {id:$id, nome:$nome, descricao:$descricao, preco:$preco})
              -[:VENDIDO_POR]->(v)
        """,
        idv=id_vendedor, id=id, nome=nome, descricao=descricao, preco=preco,
    )
    print("Inserido com id:", id)


def read_produto():
    nome = input("Nome para buscar (Enter para listar todos): ")
    if nome:
        cypher = (
            "MATCH (p:Produto {nome:$nome}) "
            "OPTIONAL MATCH (p)-[:VENDIDO_POR]->(v:Vendedor) RETURN p, v"
        )
        rows = run(cypher, nome=nome)
    else:
        rows = run(
            "MATCH (p:Produto) "
            "OPTIONAL MATCH (p)-[:VENDIDO_POR]->(v:Vendedor) RETURN p, v ORDER BY p.id"
        )
    for r in rows:
        p, v = r["p"], r["v"]
        vendedor = v["nome"] if v else "sem vendedor"
        print(
            f"[{p['id']}] {p['nome']} | {p['descricao']} | "
            f"R${p['preco']:.2f} | Vendedor: {vendedor}"
        )


def update_produto():
    id = int(input("ID do produto: "))
    if not run("MATCH (p:Produto {id:$id}) RETURN p", id=id):
        print("Produto não encontrado")
        return

    novos = {}
    nome = input("Novo nome (Enter para manter): ")
    descricao = input("Nova descrição (Enter para manter): ")
    preco = input("Novo preço (Enter para manter): ")
    if nome:
        novos["nome"] = nome
    if descricao:
        novos["descricao"] = descricao
    if preco:
        novos["preco"] = float(preco)

    if novos:
        run(
            f"MATCH (p:Produto {{id:$id}}) SET {montar_set('p', novos)}",
            id=id, **novos,
        )

    novo_vendedor = input("Novo ID vendedor (-1 listar / Enter manter): ")
    if novo_vendedor == "-1":
        list_vendedores()
        novo_vendedor = input("Novo ID vendedor: ")
    if novo_vendedor:
        idv = int(novo_vendedor)
        if not run("MATCH (v:Vendedor {id:$id}) RETURN v", id=idv):
            print("Vendedor não encontrado, vínculo mantido")
        else:
            run("MATCH (:Produto {id:$id})-[r:VENDIDO_POR]->() DELETE r", id=id)
            run(
                "MATCH (p:Produto {id:$id}), (v:Vendedor {id:$idv}) "
                "CREATE (p)-[:VENDIDO_POR]->(v)",
                id=id, idv=idv,
            )

    print("Atualizado com sucesso")


def delete_produto():
    nome = input("Nome do produto: ")
    res = run(
        "MATCH (p:Produto {nome:$nome}) DETACH DELETE p RETURN count(p) AS n",
        nome=nome,
    )
    print("Deletado:", res[0]["n"])


# Compra
def list_produtos():
    for r in run("MATCH (p:Produto) RETURN p.id AS id, p.nome AS nome"):
        print(r["id"], r["nome"])


def list_usuarios():
    for r in run("MATCH (u:Usuario) RETURN u.id AS id, u.nome AS nome"):
        print(r["id"], r["nome"])


def create_compra():
    id = proximo_id("Compra")

    while True:
        id_produto = int(input("ID produto (-1 listar / -2 sair): "))
        if id_produto == -2:
            return
        if id_produto == -1:
            list_produtos()
            continue
        prod = run("MATCH (p:Produto {id:$id}) RETURN p", id=id_produto)
        if prod:
            preco = prod[0]["p"]["preco"]
            break
        print("Produto não encontrado")

    while True:
        id_usuario = int(input("ID usuário (-1 listar / -2 sair): "))
        if id_usuario == -2:
            return
        if id_usuario == -1:
            list_usuarios()
            continue
        if run("MATCH (u:Usuario {id:$id}) RETURN u", id=id_usuario):
            break
        print("Usuário não encontrado")

    run(
        """
        MATCH (u:Usuario {id:$idu}), (p:Produto {id:$idp})
        CREATE (u)-[:FEZ]->
               (c:Compra {id:$id, preco_compra:$preco, data:$data})
               -[:REFERE]->(p)
        """,
        idu=id_usuario, idp=id_produto, id=id, preco=preco, data=datetime.now(),
    )
    print("Compra inserida com id:", id)


def read_compras():
    rows = run(
        "MATCH (u:Usuario)-[:FEZ]->(c:Compra)-[:REFERE]->(p:Produto) "
        "RETURN c, u.nome AS usuario, p.nome AS produto ORDER BY c.data DESC"
    )
    for r in rows:
        c = r["c"]
        print(
            f"[{c['id']}] {r['produto']} — {r['usuario']} — "
            f"R${c['preco_compra']:.2f} — {formatar_data(c['data'])}"
        )


def update_compra():
    id = int(input("ID da compra: "))
    atual = run(
        "MATCH (u:Usuario)-[:FEZ]->(c:Compra {id:$id})-[:REFERE]->(p:Produto) "
        "RETURN u.id AS uid, p.id AS pid",
        id=id,
    )
    if not atual:
        print("Compra não encontrada")
        return

    novo_produto = input("Novo ID produto (Enter para manter): ")
    if novo_produto:
        idp = int(novo_produto)
        prod = run("MATCH (p:Produto {id:$id}) RETURN p", id=idp)
        if not prod:
            print("Produto não encontrado, campo ignorado")
        else:
            run("MATCH (c:Compra {id:$id})-[r:REFERE]->() DELETE r", id=id)
            run(
                "MATCH (c:Compra {id:$id}), (p:Produto {id:$idp}) "
                "CREATE (c)-[:REFERE]->(p) SET c.preco_compra = $preco",
                id=id, idp=idp, preco=prod[0]["p"]["preco"],
            )

    novo_usuario = input("Novo ID usuário (Enter para manter): ")
    if novo_usuario:
        idu = int(novo_usuario)
        if not run("MATCH (u:Usuario {id:$id}) RETURN u", id=idu):
            print("Usuário não encontrado, campo ignorado")
        else:
            run("MATCH ()-[r:FEZ]->(c:Compra {id:$id}) DELETE r", id=id)
            run(
                "MATCH (u:Usuario {id:$idu}), (c:Compra {id:$id}) "
                "CREATE (u)-[:FEZ]->(c)",
                idu=idu, id=id,
            )

    print("Compra atualizada com sucesso")


def delete_compra():
    id = int(input("ID da compra: "))
    confirmacao = input(f"Confirmar exclusão da compra {id}? (s/n): ")
    if confirmacao.lower() != "s":
        print("Operação cancelada")
        return
    res = run(
        "MATCH (c:Compra {id:$id}) DETACH DELETE c RETURN count(c) AS n", id=id
    )
    print("Deletado:", res[0]["n"])


CRUD = {
    "1": ("Usuário", create_usuario, read_usuario, update_usuario, delete_usuario),
    "2": ("Vendedor", create_vendedor, read_vendedor, update_vendedor, delete_vendedor),
    "3": ("Produto", create_produto, read_produto, update_produto, delete_produto),
    "4": ("Compra", create_compra, read_compras, update_compra, delete_compra),
}


def main():
    preparar_esquema()
    try:
        while True:
            print("\n1-Usuário\n2-Vendedor\n3-Produto\n4-Compra\nS-Sair")
            op = input("Opção: ")
            if op.upper() == "S":
                break

            entidade = CRUD.get(op)
            if not entidade:
                continue

            _, criar, ler, atualizar, deletar = entidade
            print("1-Create\n2-Read\n3-Update\n4-Delete")
            sub = input("Opção: ")
            if sub == "1":
                criar()
            elif sub == "2":
                ler()
            elif sub == "3":
                atualizar()
            elif sub == "4":
                deletar()
    finally:
        driver.close()
        print("Tchau!")


if __name__ == "__main__":
    main()
