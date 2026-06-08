from pathlib import Path
from werkzeug.utils import secure_filename
from config import Config
from models.db import execute, fetchall, fetchone

ALLOWED_DOC_EXT = {'.pdf'}

FUENTES_BASE = [
    {'titulo':'Ecuaciones diferenciales con aplicaciones de modelado','autor':'Dennis G. Zill','editorial':'Cengage / texto guía','anio':'','tema':'Ecuaciones diferenciales','archivo':'zill_ecuaciones_diferenciales.pdf','descripcion':'Libro base para definición, clasificación, modelos de primer orden, problemas con valores iniciales, ecuaciones exactas y aplicaciones como crecimiento, decaimiento, enfriamiento, mezclas y circuitos.','uso_proyecto':'Sustenta la teoría principal de ChronoCarbon: exactas, no exactas, C-14, modelos diferenciales y taller aplicado.','capitulos_clave':'Cap. 1: introducción y modelos; Cap. 2: ecuaciones de primer orden; sección de ecuaciones exactas.','paginas_clave':'Definición y clasificación; problemas con valores iniciales; modelos matemáticos; ecuaciones exactas.','palabras_clave':'ecuaciones diferenciales, exactas, modelos, carbono-14, valor inicial'},
    {'titulo':'Secuencia didáctica corregida','autor':'Proyecto académico','editorial':'Material de clase','anio':'','tema':'Didáctica con Python','archivo':'secuencia_didactica_corregida.pdf','descripcion':'Documento usado para justificar la ruta de aprendizaje: diagnóstico, exploración, formalización, transferencia y uso del error como oportunidad de aprendizaje.','uso_proyecto':'Justifica que ChronoCarbon no sea solo una calculadora, sino una plataforma educativa con retroalimentación, misiones y verificación.','capitulos_clave':'Secuencia de aprendizaje, mediación didáctica, Python y SymPy.','paginas_clave':'Ruta didáctica y actividades con programación matemática.','palabras_clave':'secuencia didáctica, Python, SymPy, aprendizaje, errores'},
    {'titulo':'Lecciones de Cálculo Integral','autor':'Hernán Alberto Escobar Jiménez, Segundo Javier Caicedo Zambrano y Oscar Fernando Soto Ágreda','editorial':'Editorial Universidad de Nariño','anio':'2023','tema':'Cálculo integral','archivo':'lecciones_calculo_integral_unarino.pdf','descripcion':'Texto universitario de cálculo integral. Explica integral indefinida como antiderivada, propiedades, integrales inmediatas, sustitución, partes, integrales trigonométricas, racionales, aplicaciones e impropias.','uso_proyecto':'Refuerza el módulo de Integrales básicas, SymPy Lab y el paso a paso de ecuaciones exactas, porque las exactas requieren integrar M o N para construir la función potencial.','capitulos_clave':'Cap. 1: Elementos fundamentales de integración; Cap. 2: integral definida; Cap. 3: aplicaciones; Cap. 4: impropias.','paginas_clave':'Índice pp. 6-7; introducción p. 8; integral indefinida p. 10; propiedades p. 12; tabla de integrales p. 13.','palabras_clave':'integral indefinida, antiderivada, tabla de integrales, aplicaciones'},
    {'titulo':'Cálculo diferencial e integral','autor':'Edwin J. Purcell, Dale Varberg y Steven E. Rigdon','editorial':'Pearson Educación, novena edición','anio':'2007','tema':'Cálculo diferencial e integral','archivo':'purcell_varberg_rigdon_calculo.pdf','descripcion':'Libro amplio de cálculo que incluye preliminares, límites, derivadas, aplicaciones, integral definida, técnicas de integración, crecimiento y decaimiento exponencial y ecuaciones diferenciales de primer orden.','uso_proyecto':'Apoya derivadas, integrales, gráficas, estimación, crecimiento/decaimiento y el uso de tecnología como sistemas de álgebra computacional.','capitulos_clave':'Cap. 2 derivada; Cap. 3 aplicaciones e introducción a ED; Cap. 4 integral definida; Cap. 6 crecimiento/decaimiento y ED lineales; Cap. 7 técnicas de integración.','paginas_clave':'Contenido pp. 10-12; uso de tecnología y CAS en el prefacio pp. 14-15; cálculo simbólico en preliminares p. 22.','palabras_clave':'derivadas, integrales, CAS, ecuaciones diferenciales, crecimiento, decaimiento'},
    {'titulo':'Taller No. 4: Ecuaciones exactas','autor':'UNAB','editorial':'Material de taller','anio':'','tema':'Ecuaciones exactas','archivo':'taller_ecuaciones_exactas_unab.pdf','descripcion':'Taller corto sobre ecuaciones exactas. Explica diferencial total, criterio de exactitud, método para resolver y validación con herramienta externa.','uso_proyecto':'Guía el módulo Exactas, el Verificador de solución y el enfoque de validar respuestas con software. Se adapta a SymPy en lugar de depender de Wolfram Alpha.','capitulos_clave':'Diferencial total, criterio M_y=N_x, función potencial y ejercicios propuestos.','paginas_clave':'Objetivo p. 2; criterio y método pp. 2-3; ejemplo y validación pp. 4-5.','palabras_clave':'exactas, diferencial total, función potencial, validación'},
    {'titulo':'Lección 3: Diferenciales exactas y factores integrantes','autor':'Rafael Ortega Ríos / Gian Nicola Rossodivita','editorial':'Apuntes de Ecuaciones Diferenciales I','anio':'','tema':'Exactas y factores integrantes','archivo':'diferenciales_exactas_factores_integrantes.pdf','descripcion':'Apuntes avanzados sobre función potencial, condición de exactitud, dominio, campos de fuerzas, trabajo, ecuación exacta y factor integrante.','uso_proyecto':'Fortalece la teoría de ecuaciones exactas y no exactas; sirve para explicar por qué el factor integrante transforma una ecuación no exacta en exacta.','capitulos_clave':'Función potencial y exactitud; ecuación diferencial exacta; factor integrante.','paginas_clave':'Función potencial pp. 2-4; ejemplo de potencial p. 4; factor integrante p. 13.','palabras_clave':'potencial, exactitud, factor integrante, no exactas'},
    {'titulo':'Tema 4: Integrales - Teoría','autor':'Esther Gil Cid','editorial':'UNED, Departamento de Matemática Aplicada I','anio':'','tema':'Integrales','archivo':'tema4_integrales_teoria_uned.pdf','descripcion':'Material teórico sobre integrales definidas e indefinidas, teorema fundamental del cálculo, integrales inmediatas, métodos de integración y cálculo de áreas.','uso_proyecto':'Refuerza la explicación para estudiantes: integral como área, integral como operación inversa de derivar y uso de primitivas para resolver modelos.','capitulos_clave':'Ficha 1: definidas e indefinidas; Ficha 2: Teorema fundamental; Ficha 3: inmediatas; Ficha 4: métodos.','paginas_clave':'Objetivos p. 4; área bajo la curva p. 5; integral definida p. 6; primitiva p. 7; tabla p. 8; Barrow p. 10.','palabras_clave':'integral definida, indefinida, primitivas, áreas, Barrow'},
]

def asegurar_tabla():
    execute("""CREATE TABLE IF NOT EXISTS libros_biblioteca(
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
    )""")

def inicializar_fuentes_base():
    asegurar_tabla()
    for libro in FUENTES_BASE:
        existe = fetchone('SELECT id_libro FROM libros_biblioteca WHERE archivo=%s', (libro['archivo'],))
        if not existe:
            crear_libro(libro, None)

def crear_libro(data, file_storage=None, usuario_id=None):
    asegurar_tabla()
    archivo = data.get('archivo', '')
    if file_storage and file_storage.filename:
        ext = Path(file_storage.filename).suffix.lower()
        if ext not in ALLOWED_DOC_EXT:
            raise ValueError('Solo se permiten archivos PDF.')
        docs_path = Path(Config.DOCS_UPLOAD_FOLDER)
        if not docs_path.is_absolute(): docs_path = Path.cwd() / docs_path
        docs_path.mkdir(parents=True, exist_ok=True)
        base = secure_filename(Path(file_storage.filename).stem) or 'libro'
        filename = f"{base}.pdf"; candidate = docs_path / filename; n = 1
        while candidate.exists():
            filename = f"{base}_{n}.pdf"; candidate = docs_path / filename; n += 1
        file_storage.save(candidate); archivo = filename
    if not archivo:
        raise ValueError('Debes cargar un PDF o indicar un archivo existente.')
    titulo = data.get('titulo','').strip()
    if not titulo:
        raise ValueError('El título del libro es obligatorio.')
    return execute('''INSERT INTO libros_biblioteca(titulo,autor,editorial,anio,tema,tipo,archivo,descripcion,uso_proyecto,capitulos_clave,paginas_clave,palabras_clave,subido_por)
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)''', (titulo, data.get('autor','').strip(), data.get('editorial','').strip(), data.get('anio','').strip(), data.get('tema','').strip(), data.get('tipo','PDF').strip(), archivo, data.get('descripcion','').strip(), data.get('uso_proyecto','').strip(), data.get('capitulos_clave','').strip(), data.get('paginas_clave','').strip(), data.get('palabras_clave','').strip(), usuario_id))

def listar_libros(q='', tema=''):
    inicializar_fuentes_base()
    params=[]; where=[]
    if q:
        like=f"%{q}%"; where.append('(titulo LIKE %s OR autor LIKE %s OR descripcion LIKE %s OR palabras_clave LIKE %s OR uso_proyecto LIKE %s)'); params += [like, like, like, like, like]
    if tema:
        where.append('tema=%s'); params.append(tema)
    sql='SELECT * FROM libros_biblioteca'
    if where: sql += ' WHERE ' + ' AND '.join(where)
    sql += ' ORDER BY fecha_subida DESC, titulo ASC'
    return fetchall(sql, tuple(params))

def obtener_temas():
    inicializar_fuentes_base()
    rows = fetchall('SELECT DISTINCT tema FROM libros_biblioteca WHERE tema<>"" ORDER BY tema')
    return [r['tema'] for r in rows]

def mapa_fuentes():
    return [
        {'tema':'Integral indefinida y antiderivada','fuente':'Lecciones de Cálculo Integral / UNED','uso':'Explica que integrar es encontrar una primitiva; útil para exactas porque se integra M o N para construir F(x,y).'},
        {'tema':'Derivadas, reglas y tecnología CAS','fuente':'Purcell, Varberg y Rigdon','uso':'Sirve para explicar cálculo simbólico, estimación, gráficas y uso de sistemas de álgebra computacional.'},
        {'tema':'Exactas','fuente':'Taller UNAB + Apuntes ED1L3','uso':'Base para el criterio M_y=N_x, diferencial total, función potencial y validación.'},
        {'tema':'No exactas','fuente':'ED1L3','uso':'Base para explicar el factor integrante μ(x) o μ(y) y la transformación a exacta.'},
        {'tema':'Modelos diferenciales','fuente':'Zill','uso':'Base para C-14, crecimiento, decaimiento, enfriamiento, mezclas y circuitos.'},
        {'tema':'Didáctica con Python','fuente':'Secuencia didáctica corregida','uso':'Justifica la ruta de aprendizaje: teoría, práctica, error, verificación y juego.'},
    ]
