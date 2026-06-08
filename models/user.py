from werkzeug.security import generate_password_hash, check_password_hash
from models.db import fetchone, fetchall, execute, crear_notificacion, guardar_historial


def crear_usuario(nombre, apellido, correo, usuario, password):
    password_hash = generate_password_hash(password)
    uid = execute("INSERT INTO usuarios(nombre,apellido,correo,usuario,password_hash) VALUES(%s,%s,%s,%s,%s)", (nombre, apellido, correo, usuario, password_hash))
    crear_notificacion(uid, "Bienvenido a ChronoCarbon", "Tu cuenta fue creada correctamente.", "success")
    guardar_historial(uid, "Registro", "Usuario registrado en la plataforma", "Autenticación")
    return uid


def buscar_por_login(login):
    return fetchone("SELECT * FROM usuarios WHERE correo=%s OR usuario=%s", (login, login))


def buscar_por_id(id_usuario):
    return fetchone("SELECT * FROM usuarios WHERE id_usuario=%s", (id_usuario,))


def validar_login(login, password):
    user = buscar_por_login(login)
    if not user: return None
    if check_password_hash(user['password_hash'], password):
        execute("UPDATE usuarios SET ultimo_acceso=CURRENT_TIMESTAMP WHERE id_usuario=%s", (user['id_usuario'],))
        return user
    return None


def actualizar_perfil(id_usuario, nombre, apellido, biografia, institucion, nivel_academico, tema_favorito, foto=None):
    if foto:
        execute("""UPDATE usuarios SET nombre=%s, apellido=%s, biografia=%s, institucion=%s, nivel_academico=%s, tema_favorito=%s, foto_perfil=%s WHERE id_usuario=%s""", (nombre,apellido,biografia,institucion,nivel_academico,tema_favorito,foto,id_usuario))
    else:
        execute("""UPDATE usuarios SET nombre=%s, apellido=%s, biografia=%s, institucion=%s, nivel_academico=%s, tema_favorito=%s WHERE id_usuario=%s""", (nombre,apellido,biografia,institucion,nivel_academico,tema_favorito,id_usuario))
    crear_notificacion(id_usuario, "Perfil actualizado", "Tus datos de perfil fueron guardados.", "success")


def cambiar_credenciales(id_usuario, usuario, correo, actual, nueva=None):
    u = buscar_por_id(id_usuario)
    if not check_password_hash(u['password_hash'], actual):
        raise ValueError("La contraseña actual no coincide.")
    if nueva:
        password_hash = generate_password_hash(nueva)
        execute("UPDATE usuarios SET usuario=%s, correo=%s, password_hash=%s WHERE id_usuario=%s", (usuario, correo, password_hash, id_usuario))
    else:
        execute("UPDATE usuarios SET usuario=%s, correo=%s WHERE id_usuario=%s", (usuario, correo, id_usuario))
    crear_notificacion(id_usuario, "Credenciales actualizadas", "Tus credenciales fueron modificadas correctamente.", "success")


def sumar_puntos(id_usuario, puntos):
    execute("UPDATE usuarios SET puntos_totales = puntos_totales + %s WHERE id_usuario=%s", (puntos, id_usuario))
