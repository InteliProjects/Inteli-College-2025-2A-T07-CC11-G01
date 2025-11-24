def dynamic_update(conn, table, id_col, id_val, payload):
    data = {k: v for k, v in payload.items() if v is not None}
    if not data:
        return 0
    sets = ", ".join([f"{k} = ?" for k in data.keys()])
    values = list(data.values()) + [id_val]
    sql = f"UPDATE {table} SET {sets} WHERE {id_col} = ?"
    cur = conn.execute(sql, values)
    conn.commit()
    return cur.rowcount