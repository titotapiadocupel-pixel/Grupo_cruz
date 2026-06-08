from collections import Counter
from models.db import fetchall, fetchone
from models.juego import MISIONES
from models.user import buscar_por_id

RUTA_APRENDIZAJE = [
    {
        'fase': '1. Diagnóstico',
        'icono': 'bi-search-heart',
        'objetivo': 'Reconocer qué sabe el estudiante antes de resolver.',
        'accion': 'Iniciar en Teoría, revisar Derivadas e Integrales básicas y resolver una misión sencilla.',
        'resultado': 'El sistema permite detectar errores comunes como confundir variables, signos o porcentajes.'
    },
    {
        'fase': '2. Exploración',
        'icono': 'bi-terminal',
        'objetivo': 'Probar modelos con Python y SymPy sin miedo al error.',
        'accion': 'Usar SymPy Lab, Solver y gráficas para experimentar con ecuaciones.',
        'resultado': 'El estudiante observa resultados inmediatos, compara y corrige.'
    },
    {
        'fase': '3. Formalización',
        'icono': 'bi-journal-code',
        'objetivo': 'Explicar el procedimiento matemático paso a paso.',
        'accion': 'Leer la solución humana, la fórmula en LaTeX, el código y la justificación del modelo.',
        'resultado': 'El estudiante comprende por qué se usa cada ecuación, no solo cuál es la respuesta.'
    },
    {
        'fase': '4. Transferencia',
        'icono': 'bi-rocket-takeoff',
        'objetivo': 'Aplicar lo aprendido en nuevos contextos.',
        'accion': 'Resolver Taller, Juego, C-14, exactas, no exactas y generar reporte académico.',
        'resultado': 'El aprendizaje se evidencia en historial, puntos, medallas y reporte final.'
    },
]

ERRORES_COMUNES = [
    {
        'tema': 'Carbono-14',
        'error': 'Usar 35 como porcentaje dentro de la fórmula en lugar de 0.35.',
        'por_que': 'El modelo usa proporción, no porcentaje completo.',
        'correccion': 'Convertir: p = 35/100 = 0.35 antes de aplicar t = -ln(p)/k.',
        'ejemplo': 'Si queda 35% de C-14, usar p=0.35.'
    },
    {
        'tema': 'Exactas',
        'error': 'Confundir M con N.',
        'por_que': 'No se identifica qué expresión acompaña a dx y cuál a dy.',
        'correccion': 'En M(x,y)dx + N(x,y)dy = 0, M acompaña a dx y N acompaña a dy.',
        'ejemplo': '(2xy+3)dx + (x²+4y)dy = 0: M=2xy+3, N=x²+4y.'
    },
    {
        'tema': 'Exactas',
        'error': 'Derivar con respecto a la variable equivocada.',
        'por_que': 'Para comprobar exactitud se necesita comparar M_y con N_x, no M_x con N_y.',
        'correccion': 'Derivar M respecto a y y N respecto a x.',
        'ejemplo': 'M=2xy+3 => M_y=2x; N=x²+4y => N_x=2x.'
    },
    {
        'tema': 'Integración',
        'error': 'Olvidar la constante C en la solución final.',
        'por_que': 'Las soluciones implícitas de primer orden representan una familia de curvas.',
        'correccion': 'Escribir F(x,y)=C al final.',
        'ejemplo': 'x²y+3x+2y²=C.'
    },
    {
        'tema': 'No exactas',
        'error': 'Pensar que toda no exacta se resuelve automáticamente con el mismo factor.',
        'por_que': 'Algunas requieren μ(x), otras μ(y), y otras métodos más avanzados.',
        'correccion': 'Probar criterios para factor integrante; si no funciona, usar dsolve o explicar limitación.',
        'ejemplo': 'Si ((M_y-N_x)/N) depende solo de x, puede existir μ(x).'
    },
    {
        'tema': 'SymPy',
        'error': 'Escribir 2xy en vez de 2*x*y.',
        'por_que': 'Python exige el operador * para multiplicar.',
        'correccion': 'Usar 2*x*y + 3.',
        'ejemplo': 'Correcto: x**2 + 4*y. Incorrecto: x^2 + 4y.'
    },
    {
        'tema': 'SymPy',
        'error': 'Usar ^ para potencias.',
        'por_que': 'En Python, ^ es operador XOR, no potencia matemática.',
        'correccion': 'Usar ** para potencias.',
        'ejemplo': 'x**2 representa x².'
    },
]

MEDALLAS_BASE = [
    {'id':'c14','nombre':'Investigador C-14','icono':'bi-radioactive','descripcion':'Completó o practicó modelos de Carbono-14.', 'condicion':'Resolver una misión C-14 o registrar cálculo C-14.'},
    {'id':'exactas','nombre':'Maestro de Exactas','icono':'bi-bezier2','descripcion':'Trabajó ecuaciones diferenciales exactas.', 'condicion':'Resolver una misión o análisis de exactas.'},
    {'id':'no_exactas','nombre':'Corrector de Modelos','icono':'bi-exclamation-diamond','descripcion':'Identificó modelos no exactos o factor integrante.', 'condicion':'Resolver una misión o análisis de no exactas.'},
    {'id':'sympy','nombre':'Explorador SymPy','icono':'bi-cpu','descripcion':'Usó herramientas simbólicas de Python.', 'condicion':'Utilizar SymPy Lab o Solver.'},
    {'id':'taller','nombre':'Investigador Diferencial','icono':'bi-journal-check','descripcion':'Practicó con taller, teoría y modelos aplicados.', 'condicion':'Registrar varias actividades o visitar módulos académicos.'},
]

def _count_respuestas(id_usuario):
    rows = fetchall('SELECT * FROM respuestas_juego WHERE id_usuario=%s', (id_usuario,))
    correctas = [r for r in rows if str(r.get('resultado','')).lower() == 'correcto']
    return rows, correctas

def obtener_resumen_progreso(id_usuario):
    usuario = buscar_por_id(id_usuario) or {}
    historial = fetchall('SELECT * FROM historial_actividad WHERE id_usuario=%s ORDER BY id_historial DESC LIMIT 100', (id_usuario,))
    notificaciones = fetchall('SELECT * FROM notificaciones WHERE id_usuario=%s ORDER BY id_notificacion DESC LIMIT 20', (id_usuario,))
    respuestas, correctas = _count_respuestas(id_usuario)
    modulos = [h.get('modulo') or 'General' for h in historial]
    conteo_modulos = Counter(modulos)
    tema_mas = conteo_modulos.most_common(1)[0][0] if conteo_modulos else 'Aún sin actividad'
    puntos_juego = sum(int(r.get('puntos_obtenidos') or 0) for r in respuestas)
    total_misiones = len(MISIONES)
    progreso_pct = round((len({r.get('id_mision') for r in correctas}) / total_misiones) * 100, 1) if total_misiones else 0
    return {
        'usuario': usuario,
        'historial': historial,
        'notificaciones': notificaciones,
        'respuestas': respuestas,
        'correctas': correctas,
        'misiones_correctas': len({r.get('id_mision') for r in correctas}),
        'total_misiones': total_misiones,
        'progreso_pct': progreso_pct,
        'total_actividades': len(historial),
        'tema_mas_practicado': tema_mas,
        'conteo_modulos': dict(conteo_modulos),
        'puntos_juego': puntos_juego,
        'nivel_nombre': _nivel_nombre(usuario.get('puntos_totales', 0), len(correctas)),
    }

def _nivel_nombre(puntos, correctas):
    try: puntos = int(puntos or 0)
    except Exception: puntos = 0
    if puntos >= 900 or correctas >= 8: return 'Investigador diferencial avanzado'
    if puntos >= 500 or correctas >= 5: return 'Analista matemático'
    if puntos >= 200 or correctas >= 2: return 'Explorador de modelos'
    return 'Aprendiz ChronoCarbon'

def obtener_medallas(resumen):
    hist_text = ' '.join([f"{h.get('accion','')} {h.get('descripcion','')} {h.get('modulo','')}" for h in resumen.get('historial', [])]).lower()
    respuestas = resumen.get('respuestas', [])
    ids_correctas = {int(r.get('id_mision') or 0) for r in resumen.get('correctas', [])}
    earned = {
        'c14': (1 in ids_correctas) or ('carbono' in hist_text) or ('c-14' in hist_text),
        'exactas': (2 in ids_correctas) or ('exacta' in hist_text),
        'no_exactas': (3 in ids_correctas) or ('no exacta' in hist_text) or ('factor' in hist_text),
        'sympy': ('sympy' in hist_text) or ('solver' in hist_text),
        'taller': resumen.get('total_actividades', 0) >= 5 or ('taller' in hist_text),
    }
    out=[]
    for m in MEDALLAS_BASE:
        item=dict(m)
        item['ganada']=bool(earned.get(m['id']))
        out.append(item)
    return out
