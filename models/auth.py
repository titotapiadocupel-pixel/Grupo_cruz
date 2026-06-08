from datetime import datetime, timedelta
import secrets
from werkzeug.security import generate_password_hash
from models.db import execute, fetchone, crear_notificacion
from models.user import buscar_por_login


def crear_token_recuperacion(correo_o_usuario):
    user = buscar_por_login(correo_o_usuario)
    if not user:
        return None
    token = secrets.token_urlsafe(32)
    exp = (datetime.now() + timedelta(minutes=30)).strftime('%Y-%m-%d %H:%M:%S')
    execute("INSERT INTO tokens_recuperacion(id_usuario, token, fecha_expiracion) VALUES(%s,%s,%s)", (user['id_usuario'], token, exp))
    crear_notificacion(user['id_usuario'], "Recuperación de contraseña", "Se generó un token para restablecer tu contraseña.", "warning")
    return token


def validar_token(token):
    row = fetchone("SELECT * FROM tokens_recuperacion WHERE token=%s AND usado=0", (token,))
    if not row: return None
    # sqlite compares text dates okay in this format
    if row['fecha_expiracion'] < datetime.now().strftime('%Y-%m-%d %H:%M:%S'):
        return None
    return row


def restablecer_password(token, nueva_password):
    row = validar_token(token)
    if not row:
        raise ValueError("Token inválido o expirado.")
    password_hash = generate_password_hash(nueva_password)
    execute("UPDATE usuarios SET password_hash=%s WHERE id_usuario=%s", (password_hash, row['id_usuario']))
    execute("UPDATE tokens_recuperacion SET usado=1 WHERE token=%s", (token,))
    crear_notificacion(row['id_usuario'], "Contraseña restablecida", "Tu contraseña fue cambiada correctamente.", "success")
    return True
