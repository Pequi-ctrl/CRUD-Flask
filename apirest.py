import requests
import json
import os
import re

# usuario  = "ronald@gmail.com"
# password = "123456"

# salir de la ejecucion = "salir"

URL_BASE = "http://localhost:5000/user"
usuario_autenticado = None  

def limpiar_pantalla():
    os.system('cls' if os.name == 'nt' else 'clear')

def procesar_input_ids(texto):
    if texto.strip().lower() == 'salir': return "salir"
    try:
        return [int(x.strip()) for x in texto.split(",") if x.strip().isdigit()]
    except: return []

def validar_correo(correo):
    if correo.lower() == 'salir': return True
    patron = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return bool(re.match(patron, correo))

def validar_texto_vacio(texto):
    return not bool(texto.strip())

def crear_usuarios_masivo():
    while True:
        limpiar_pantalla()
        print("=" * 55)
        print("                   1. CREAR USUARIOS                  ")
        print("=" * 55)
        
        while True:
            nombre = input("Ingrese el nombre del usuario: ").strip()
            if validar_texto_vacio(nombre): continue
            break
        if nombre.lower() == 'salir': break
            
        while True:
            correo = input(f"Ingrese el email de {nombre}: ").strip()
            if not validar_correo(correo): continue
            break
        if correo.lower() == 'salir': break
            
        while True:
            password = input(f"Ingrese la contraseña para {nombre}: ").strip()
            if validar_texto_vacio(password): continue
            break
        if password.lower() == 'salir': break
            
        usuarios = [{"username": nombre, "email": correo, "password": password}]
        response = requests.post(f"{URL_BASE}/masivo", data=json.dumps({"usuarios": usuarios}), headers={'Content-Type': 'application/json'})
        print(f"\n[Servidor]: {response.json().get('message', response.text)}")
        
        if input("\n¿Desea crear otro usuario? (s/n): ").strip().lower() != 's': break

def leer_usuarios():
    limpiar_pantalla()
    print("=" * 55)
    print("                   2. LEER USUARIOS                   ")
    print("=" * 55)
    print("1. Lista de usuarios activos")
    print("2. Lista de usuarios inactivos")
    print("3. Ver TODOS")
    print("=" * 55)
    sub_opcion = input("\nEscoja la lista que desea ver: ")
    
    url = URL_BASE
    if sub_opcion == "1": url += "?estado=ACTIVO"
    elif sub_opcion == "2": url += "?estado=INACTIVO"
        
    response = requests.get(url)
    data = response.json().get('data', [])
    
    if not data:
        print("\nNo se encontraron registros.")
    else:
        print("=" * 108)
        print(f"{'ID':<5} | {'NOMBRE':<12} | {'CORREO':<22} | {'ESTADO':<9} | {'CREADO EL':<22} | {'MODIFICADO EL':<22}")
        print("=" * 108)
        for u in data:
            print(f"{u['id']:<5} | {u['nombres']:<12} | {u['correo']:<22} | {u['estado']:<9} | {u['creado']:<22} | {u['actualizado']:<22}")

    print("=" * 108)

    input("\nPresione Enter para regresar...")

def actualizar_usuarios_interactivo():
    while True:
        limpiar_pantalla()
        print("=" * 55)
        print("                 3. ACTUALIZAR USUARIOS                  ")
        print("=" * 55)
        print("1. Actualizar estado\n2. Actualizar nombre\n3. Actualizar correo\n4. Regresar")
        print("=" * 55)
        
        opc = input("\nElija una opción (1-4): ")
        if opc == "4": break
        if opc not in ["1", "2", "3"]: continue
            
        entrada_ids = input("\nIngrese el ID del usuario a modificar: ")
        lista_ids = procesar_input_ids(entrada_ids)
        if lista_ids == "salir": break
        if not lista_ids: continue
            
        campo, valor = "", ""
        if opc == "1":
            campo = "estado"
            estado_opc = input("\n1. Activo\n2. Inactivo\nEscoja estado o 'salir': ").strip()
            if estado_opc.lower() == 'salir': continue
            valor = "ACTIVO" if estado_opc == "1" else "INACTIVO"
        elif opc == "2":
            campo = "username"
            while True:
                valor = input("\nNUEVO nombre (o 'salir'): ").strip()
                if validar_texto_vacio(valor): continue
                break
            if valor.lower() == 'salir': continue
        elif opc == "3":
            campo = "email"
            while True:
                valor = input("\nNUEVO correo (o 'salir'): ").strip()
                if not validar_correo(valor): continue
                break
            if valor.lower() == 'salir': continue
            
        datos = {"ids": lista_ids, "campo": campo, "valor": valor, "operador_rol": usuario_autenticado['rol']}
        response = requests.put(f"{URL_BASE}/actualizar", data=json.dumps(datos), headers={'Content-Type': 'application/json'})
        print(f"\n[Servidor]: {response.json().get('message', response.text)}")
        if input("\n¿Desea actualizar otro usuario? (s/n): ").strip().lower() != 's': break

def eliminar_usuarios_masivo():
    while True:
        limpiar_pantalla()
        print("=" * 55)
        print("                 4. ELIMINAR USUARIOS                 ")
        print("=" * 55)
        entrada = input("Ingrese el ID del usuario(s) que desea eliminar: ")
        lista_ids = procesar_input_ids(entrada)
        
        if lista_ids == "salir": break
        if not lista_ids: continue
            
        datos = {
            "ids": lista_ids, 
            "operador_id": usuario_autenticado['id'], 
            "operador_rol": usuario_autenticado['rol']
        }
        
        response = requests.post(f"{URL_BASE}/eliminar", data=json.dumps(datos), headers={'Content-Type': 'application/json'})
        try:
            print(f"\n[Servidor]: {response.json().get('message')}")
        except:
            print(f"\n[Servidor]: Error ({response.status_code})")
        
        if input("\n¿Desea eliminar otro usuario? (s/n): ").strip().lower() != 's': break

def iniciar_sesion():
    limpiar_pantalla()
    print("====================================")
    print("         INICIO DE SESIÓN           ")
    print("====================================")
    correo = input("Correo electrónico: ").strip()
    if correo.lower() == 'salir': return None
    password = input("Contraseña: ").strip()
    if password.lower() == 'salir': return None
    
    try:
        response = requests.post("http://localhost:5000/login", data=json.dumps({"email": correo, "password": password}), headers={'Content-Type': 'application/json'})
        if response.status_code == 200:
            print(f"\n[Servidor]: {response.json().get('message')}")
            input("Presione Enter...")
            return response.json().get('usuario')
        print(f"\n[Servidor]: {response.json().get('message')}")
        input("Presione Enter...")
        return None
    except:
        input("\n[Error]: Servidor fuera de línea. Enter...")
        return None

def menu():
    global usuario_autenticado
    while not usuario_autenticado:
        limpiar_pantalla()
        print("====================================")
        print("   SISTEMA DE GESTIÓN DE USUARIOS   ")
        print("====================================")
        print("1. Ingresar al Sistema (Login)\n2. Salir")
        print("====================================")
        opc_inicial = input("Elija una opción: ")
        if opc_inicial == "1": usuario_autenticado = iniciar_sesion()
        elif opc_inicial == "2": return
        
    while True:
        limpiar_pantalla()
        print("=====================================")
        print(f"  SESIÓN: {usuario_autenticado['username'].upper()} | ROL: {usuario_autenticado['rol']}")
        print("=====================================")
        print("1. Crear usuario")
        print("2. Leer usuarios")
        print("3. Actualizar")
        print("4. Eliminar usuario")
        print("5. Cerrar Sesión")
        print("=====================================")
        
        opcion = input("Elija una opción (1-5): ")
        if opcion == "1":
            if usuario_autenticado['rol'] in ['ADMIN', 'SUPER_ADMIN']: crear_usuarios_masivo()
            else: input("\n[Acceso Denegado]: No tienes permisos para registrar datos. Enter...")
        elif opcion == "2": 
            leer_usuarios()
        elif opcion == "3": 
            if usuario_autenticado['rol'] in ['ADMIN', 'SUPER_ADMIN']: actualizar_usuarios_interactivo()
            else: input("\n[Acceso Denegado]: Los CLIENTE no pueden actualizar. Enter...")
        elif opcion == "4": 
            if usuario_autenticado['rol'] in ['ADMIN', 'SUPER_ADMIN']: eliminar_usuarios_masivo()
            else: input("\n[Acceso Denegado]: Los CLIENTE no pueden borrar datos. Enter...")
        elif opcion == "5": 
            usuario_autenticado = None
            menu()
            break
        else: input("\nOpción inválida...")

if __name__ == '__main__':
    menu()