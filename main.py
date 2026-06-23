from flask import Flask, request, jsonify
import bcrypt
import modelo

app = Flask(__name__)

@app.route("/user", methods=["GET"])
def GET_user():
    estado_filtro = request.args.get('estado')
    resultados = []
    result = modelo.obtener_registros(estado_filtro)
    claves = ['id', 'nombres', 'correo', 'estado', 'creado', 'actualizado']
    for objetos in result:
        lista_valores = list(objetos)
        lista_valores[4] = str(lista_valores[4])
        lista_valores[5] = str(lista_valores[5])
        list2dic = dict(zip(claves, lista_valores))
        resultados.append(list2dic)
    return jsonify({"data": resultados})

@app.route("/login", methods=["POST"])
def login():
    correo = request.json.get('email')
    password_plana = request.json.get('password')
    usuario = modelo.obtener_credenciales_por_email(correo)
    if usuario:
        user_id, username, password_cifrada_db, rol = usuario
        if bcrypt.checkpw(password_plana.encode('utf-8'), password_cifrada_db.encode('utf-8')):
            return jsonify({
                "status": "success", 
                "message": f"Acceso concedido. Rol: {rol}",
                "usuario": {"id": user_id, "username": username, "rol": rol}
            }), 200
    return jsonify({"status": "error", "message": "Credenciales incorrectas. Acceso denegado."}), 401

@app.route("/user/masivo", methods=["POST"])
def add_user_masivo():
    lista_usuarios = request.json['usuarios']
    usuarios_filtrados = []
    for u in lista_usuarios:
        if not modelo.obtener_usuario_por_email(u['email']):
            password_plana = u['password'].encode('utf-8')
            salt = bcrypt.gensalt()
            password_cifrada_str = bcrypt.hashpw(password_plana, salt).decode('utf-8')
            usuarios_filtrados.append((u['username'], u['email'], password_cifrada_str))
            
    if usuarios_filtrados:
        modelo.creacion_masiva_usuarios(usuarios_filtrados)
        return jsonify({"status": "success", "message": f"{len(usuarios_filtrados)} usuarios creados."}), 201
    return jsonify({"status": "error", "message": "Correos duplicados o inválidos."}), 400

@app.route("/user/actualizar", methods=["PUT"])
def actualizar_usuarios():
    ids = request.json['ids']
    campo = request.json['campo']
    valor = request.json['valor']
    operador_rol = request.json['operador_rol']

    roles_destino = modelo.obtener_roles_usuarios(ids)
    ids_validos = []

    for idx in ids:
        rol_target = roles_destino.get(idx)
        
        if operador_rol == 'ADMIN' and rol_target in ['ADMIN', 'SUPER_ADMIN']:
            continue
        ids_validos.append(idx)

    if not ids_validos:
        return jsonify({"status": "error", "message": "Acción denegada: No tienes rango para modificar a estos usuarios."}), 403

    modelo.actualizar_campo_masivo(ids_validos, campo, valor)
    return jsonify({"status": "success", "message": f"Modificación completada para IDs: {ids_validos}"}), 200

@app.route("/user/eliminar", methods=["POST"])
def delete_user_masivo():
    ids = request.json['ids']
    operador_id = request.json['operador_id']
    operador_rol = request.json['operador_rol']

    roles_destino = modelo.obtener_roles_usuarios(ids)
    ids_finales = []

    for idx in ids:
       
        if idx == operador_id:
            continue
        
        rol_target = roles_destino.get(idx)
        
        if operador_rol == 'ADMIN' and rol_target in ['ADMIN', 'SUPER_ADMIN']:
            continue
            
        ids_finales.append(idx)

    if not ids_finales:
        return jsonify({"status": "error", "message": "Acción denegada: Intento de autoeliminación o borrado de jerarquía protegida bloqueado."}), 403

    modelo.eliminar_masivo(ids_finales)
    return jsonify({"status": "success", "message": f"Eliminación ejecutada para IDs: {ids_finales}"}), 200

if __name__ == '__main__':
    app.run(host="localhost", port=5000, debug=True)