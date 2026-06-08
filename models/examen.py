from models.carbono14 import calcular_edad_c14
from models.solver import analizar_mn

PREGUNTAS_EXAMEN = [
    {'id':1,'tipo':'opcion','tema':'Carbono-14','pregunta':'Si una muestra conserva el 50% de Carbono-14, su edad aproximada es:', 'opciones':['1000 años','5730 años','11460 años','0 años'], 'respuesta':'5730 años', 'explicacion':'Una vida media del C-14 es aproximadamente 5730 años.'},
    {'id':2,'tipo':'texto','tema':'Exactas','pregunta':'Determina si M=2*x*y+3 y N=x**2+4*y forman una ecuación exacta. Responde: exacta o no exacta.', 'respuesta':'exacta', 'explicacion':'M_y=2*x y N_x=2*x, por tanto coinciden.'},
    {'id':3,'tipo':'texto','tema':'No exactas','pregunta':'Determina si M=y y N=2*x forman una ecuación exacta. Responde: exacta o no exacta.', 'respuesta':'no exacta', 'explicacion':'M_y=1 y N_x=2, por tanto no coinciden.'},
    {'id':4,'tipo':'opcion','tema':'SymPy','pregunta':'¿Cómo se escribe x al cuadrado en Python/SymPy?', 'opciones':['x^2','x**2','x2','powx2'], 'respuesta':'x**2', 'explicacion':'En Python el operador de potencia es **.'},
    {'id':5,'tipo':'opcion','tema':'Modelos','pregunta':'El modelo dN/dt=-kN representa:', 'opciones':['crecimiento lineal','decaimiento exponencial','una ecuación exacta siempre','mezclas únicamente'], 'respuesta':'decaimiento exponencial', 'explicacion':'La tasa de cambio negativa proporcional a la cantidad restante produce decaimiento exponencial.'},
]

def evaluar_examen(respuestas):
    detalles=[]; puntos=0
    for p in PREGUNTAS_EXAMEN:
        r = (respuestas.get(f'q{p["id"]}') or '').strip().lower()
        esperado = p['respuesta'].strip().lower()
        ok = r == esperado
        if ok: puntos += 20
        detalles.append({**p, 'usuario': r, 'correcto': ok})
    return {'puntos': puntos, 'total': 100, 'detalles': detalles, 'aprobado': puntos >= 60}
