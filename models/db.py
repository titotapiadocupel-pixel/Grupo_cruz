import os, sqlite3
from datetime import datetime, timedelta
from config import Config

try:
    import mysql.connector
except Exception:
    mysql = None


def _sqlite_path():
    path = Config.SQLITE_PATH
    if not os.path.isabs(path):
        path = os.path.join(os.getcwd(), path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


def get_conn():
    if Config.DB_ENGINE == "mysql":
        return mysql.connector.connect(host=Config.MYSQL_HOST, user=Config.MYSQL_USER, password=Config.MYSQL_PASSWORD, database=Config.MYSQL_DATABASE)
    conn = sqlite3.connect(_sqlite_path())
    conn.row_factory = sqlite3.Row
    return conn


def qmark(sql):
    return sql.replace('%s', '?') if Config.DB_ENGINE != 'mysql' else sql


def fetchone(sql, params=()):
    con = get_conn(); cur = con.cursor(); cur.execute(qmark(sql), params); row = cur.fetchone(); cur.close(); con.close(); return dict(row) if row and Config.DB_ENGINE!='mysql' else row


def fetchall(sql, params=()):
    con = get_conn(); cur = con.cursor(); cur.execute(qmark(sql), params); rows = cur.fetchall(); cur.close(); con.close();
    return [dict(r) for r in rows] if Config.DB_ENGINE!='mysql' else rows


def execute(sql, params=(), commit=True):
    con = get_conn(); cur = con.cursor(); cur.execute(qmark(sql), params);
    last_id = cur.lastrowid
    if commit: con.commit()
    cur.close(); con.close(); return last_id


def init_db():
    if Config.DB_ENGINE == 'mysql':
        return
    con = get_conn(); c = con.cursor()
    c.executescript('''
    CREATE TABLE IF NOT EXISTS usuarios(
        id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        apellido TEXT NOT NULL,
        correo TEXT UNIQUE NOT NULL,
        usuario TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        rol TEXT DEFAULT 'Estudiante',
        foto_perfil TEXT DEFAULT 'default.png',
        biografia TEXT DEFAULT '',
        institucion TEXT DEFAULT '',
        nivel_academico TEXT DEFAULT '',
        tema_favorito TEXT DEFAULT '',
        puntos_totales INTEGER DEFAULT 0,
        nivel_actual INTEGER DEFAULT 1,
        vidas INTEGER DEFAULT 3,
        estado TEXT DEFAULT 'Activo',
        fecha_registro TEXT DEFAULT CURRENT_TIMESTAMP,
        ultimo_acceso TEXT
    );
    CREATE TABLE IF NOT EXISTS calculos_carbono14(
        id_calculo INTEGER PRIMARY KEY AUTOINCREMENT,
        id_usuario INTEGER,
        nombre_muestra TEXT,
        porcentaje_restante REAL,
        vida_media INTEGER,
        constante_k REAL,
        edad_calculada REAL,
        interpretacion TEXT,
        fecha_calculo TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS historial_actividad(
        id_historial INTEGER PRIMARY KEY AUTOINCREMENT,
        id_usuario INTEGER,
        accion TEXT,
        descripcion TEXT,
        modulo TEXT,
        fecha_actividad TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS notificaciones(
        id_notificacion INTEGER PRIMARY KEY AUTOINCREMENT,
        id_usuario INTEGER,
        titulo TEXT,
        mensaje TEXT,
        tipo TEXT DEFAULT 'info',
        leida INTEGER DEFAULT 0,
        fecha_creacion TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS tokens_recuperacion(
        id_token INTEGER PRIMARY KEY AUTOINCREMENT,
        id_usuario INTEGER,
        token TEXT UNIQUE,
        usado INTEGER DEFAULT 0,
        fecha_expiracion TEXT,
        fecha_creacion TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS libros_biblioteca(
        id_libro INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL,
        autor TEXT DEFAULT '',
        editorial TEXT DEFAULT '',
        anio TEXT DEFAULT '',
        tema TEXT DEFAULT '',
        tipo TEXT DEFAULT 'PDF',
        archivo TEXT NOT NULL,
        descripcion TEXT DEFAULT '',
        uso_proyecto TEXT DEFAULT '',
        capitulos_clave TEXT DEFAULT '',
        paginas_clave TEXT DEFAULT '',
        palabras_clave TEXT DEFAULT '',
        subido_por INTEGER,
        fecha_subida TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS respuestas_juego(
        id_respuesta INTEGER PRIMARY KEY AUTOINCREMENT,
        id_usuario INTEGER,
        id_mision INTEGER,
        respuesta_usuario TEXT,
        respuesta_correcta TEXT,
        resultado TEXT,
        puntos_obtenidos INTEGER DEFAULT 0,
        uso_pista INTEGER DEFAULT 0,
        retroalimentacion TEXT,
        fecha_respuesta TEXT DEFAULT CURRENT_TIMESTAMP
    );
    ''')
    con.commit(); con.close()


def guardar_historial(id_usuario, accion, descripcion, modulo):
    execute("INSERT INTO historial_actividad(id_usuario,accion,descripcion,modulo) VALUES(%s,%s,%s,%s)", (id_usuario,accion,descripcion,modulo))


def obtener_historial(id_usuario=None, limite=50):
    if id_usuario:
        return fetchall("SELECT * FROM historial_actividad WHERE id_usuario=%s ORDER BY id_historial DESC LIMIT %s", (id_usuario, limite))
    return fetchall("SELECT * FROM historial_actividad ORDER BY id_historial DESC LIMIT %s", (limite,))


def crear_notificacion(id_usuario, titulo, mensaje, tipo='info'):
    return execute("INSERT INTO notificaciones(id_usuario,titulo,mensaje,tipo) VALUES(%s,%s,%s,%s)", (id_usuario,titulo,mensaje,tipo))


def obtener_notificaciones(id_usuario, limite=20):
    return fetchall("SELECT * FROM notificaciones WHERE id_usuario=%s ORDER BY id_notificacion DESC LIMIT %s", (id_usuario, limite))


def marcar_notificaciones_leidas(id_usuario):
    execute("UPDATE notificaciones SET leida=1 WHERE id_usuario=%s", (id_usuario,))


def guardar_calculo_carbono14(id_usuario, data, nombre_muestra='Muestra analizada'):
    return execute('''INSERT INTO calculos_carbono14(id_usuario,nombre_muestra,porcentaje_restante,vida_media,constante_k,edad_calculada,interpretacion)
    VALUES(%s,%s,%s,%s,%s,%s,%s)''', (id_usuario,nombre_muestra,data['porcentaje'],data['vida_media'],data['k'],data['edad'],data['interpretacion']))
