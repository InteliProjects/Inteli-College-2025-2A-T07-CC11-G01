import sqlite3

conn = sqlite3.connect("database.db")
cur = conn.cursor()

def processar_intencao(mensagem_id, intencao, cliente_id=None, produto_id=None):
    resultado = None

    if intencao in ('cumprimento', 'encerramento', 'feedback_positivo'):
        cur.execute("""
            UPDATE Mensagens
            SET status_processamento = 'registrado'
            WHERE rowid = ?
        """, (mensagem_id,))
        resultado = {"status": "registrado"}

    elif intencao == 'intencao_irrelevante':
        cur.execute("""
            UPDATE Mensagens
            SET status_processamento = 'ignorado'
            WHERE rowid = ?
        """, (mensagem_id,))
        resultado = {"status": "ignorado"}

    elif intencao == 'duvida_compra':
        cur.execute("""
            SELECT pedido_id, data_pedido, status, valor_total
            FROM Pedidos
            WHERE cliente_id = ?
            ORDER BY data_pedido DESC
            LIMIT 1
        """, (cliente_id,))
        pedido = cur.fetchone()
        if pedido:
            resultado = {
                "intencao": "duvida_compra",
                "cliente_id": cliente_id,
                "pedido": {
                    "pedido_id": pedido[0],
                    "data_pedido": pedido[1],
                    "status": pedido[2],
                    "valor_total": pedido[3]
                }
            }
        else:
            resultado = {"intencao": "duvida_compra"}

    elif intencao == 'pedido_troca':
        cur.execute("""
            SELECT pedido_id, data_pedido, status, valor_total
            FROM Pedidos
            WHERE cliente_id = ? AND status = 'troc'
        """, (cliente_id,))
        pedidos_troca = cur.fetchall()
        if pedidos_troca:
            resultado = {
                "intencao": "pedido_troca",
                "cliente_id": cliente_id,
                "pedidos": [
                    {"pedido_id": p[0], "data_pedido": p[1], "status": p[2], "valor_total": p[3]}
                    for p in pedidos_troca
                ]
            }
        else:
            resultado = {"intencao": "pedido_troca"}

    elif intencao == 'intencao_compra':
        cur.execute("""
            SELECT produto_id, SKU, categoria, marca, variacao, tamanhos_disponiveis, preco, quantidade_disponivel
            FROM Produtos
            WHERE produto_id = ?
        """, (produto_id,))
        produto = cur.fetchone()

        if produto:
            resultado = {
                "intencao": "intencao_compra",
                "produto": {
                    "produto_id": produto[0],
                    "SKU": produto[1],
                    "categoria": produto[2],
                    "marca": produto[3],
                    "variacao": produto[4],
                    "tamanhos_disponiveis": produto[5],
                    "preco": produto[6],
                    "disponivel": produto[7] > 0
                }
            }
        else:
            resultado = {"intencao": "intencao_compra"}

    conn.commit()
    return resultado
