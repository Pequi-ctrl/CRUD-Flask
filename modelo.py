from bd import conexion

def obtener_registros(estado_filtro=None):
    con = conexion()
    with con.cursor() as cursor:
        if estado_filtro:
            cursor.execute("SELECT id, username, email, estado, fecha_creacion, fecha_actualizacion FROM user WHERE estado = %s", (estado_filtro,))
        else:
            cursor.execute("SELECT id, username, email, estado, fecha_creacion, fecha_actualizacion FROM user")
        registros = cursor.fetchall()
    con.close()
    return registros

def creacion_masiva_usuarios(usuarios):
    con = conexion()
    with con.cursor() as cursor:
        sql = "INSERT INTO user(username, email, password) VALUES(%s, %s, %s)"   
        cursor.executemany(sql, usuarios)
    con.commit()
    con.close()

def obtener_roles_usuarios(ids):
    if not ids: return {}
    con = conexion()
    with con.cursor() as cursor:
        formato_ids = ','.join(['%s'] * len(ids))
        cursor.execute(f"SELECT id, rol FROM user WHERE id IN ({formato_ids})", ids)
        resultados = cursor.fetchall()
    con.close()
    return {fila[0]: fila[1] for fila in resultados}

def actualizar_campo_masivo(ids, campo, nuevo_valor):
    con = conexion()
    with con.cursor() as cursor:
        formato_ids = ','.join(['%s'] * len(ids))  
        sql = f"UPDATE user SET {campo} = %s WHERE id IN ({formato_ids})"
        cursor.execute(sql, [nuevo_valor] + ids)
    con.commit()
    con.close()

def eliminar_masivo(ids):
    con = conexion()
    with con.cursor() as cursor:
        formato_ids = ','.join(['%s'] * len(ids))
        sql = f"DELETE FROM user WHERE id IN ({formato_ids})"
        cursor.execute(sql, ids)
    con.commit()
    con.close()

def obtener_credenciales_por_email(correo):
    con = conexion()
    with con.cursor() as cursor:
        cursor.execute("SELECT id, username, password, rol FROM user WHERE email = %s", (correo,))
        resultado = cursor.fetchone()
    con.close()
    return resultado

def obtener_usuario_por_email(correo):
    con = conexion()
    with con.cursor() as cursor:
        cursor.execute("SELECT id FROM user WHERE email = %s", (correo,))
        resultado = cursor.fetchone()
    con.close()
    return resultado