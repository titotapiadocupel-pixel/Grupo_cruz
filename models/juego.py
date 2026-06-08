from models.carbono14 import calcular_edad_c14
from models.exactas import analizar_exacta
from models.no_exactas import analizar_no_exacta

MISIONES = [
    {"id":1,"tipo":"c14","titulo":"Laboratorio C-14","imagen":"mision_c14.png","historia":"Se encontró una muestra orgánica en una cueva antigua.","reto":"La muestra conserva el 35% de Carbono-14. Calcula la edad aproximada.","porcentaje":35,"pistas":["Convierte 35% en 0.35.","Usa t = -ln(p)/k.","k = ln(2)/5730."],"puntos":100},
    {"id":2,"tipo":"exacta","titulo":"Cámara Exacta","imagen":"mision_exactas.png","historia":"Una cámara antigua solo se abre si validas el campo matemático.","reto":"Determina si M=2*x*y+3 y N=x**2+4*y forman una ecuación exacta.","M":"2*x*y + 3","N":"x**2 + 4*y","respuesta":"exacta","pistas":["Calcula ∂M/∂y.","Calcula ∂N/∂x.","Si son iguales, es exacta."],"puntos":120},
    {"id":3,"tipo":"no_exacta","titulo":"Sensor Dañado","imagen":"mision_no_exactas.png","historia":"El sensor entrega una ecuación inestable que debe analizarse.","reto":"Determina si M=y y N=2*x forman una ecuación exacta o no exacta.","M":"y","N":"2*x","respuesta":"no exacta","pistas":["∂M/∂y = 1.","∂N/∂x = 2.","Como no son iguales, no es exacta."],"puntos":130}
]

def obtener_mision(num=1):
    for m in MISIONES:
        if m["id"] == int(num): return m
    return MISIONES[0]

def evaluar_mision(mision, respuesta):
    tipo = mision["tipo"]
    if tipo == "c14":
        correcto = calcular_edad_c14(mision["porcentaje"])["edad"]
        try: r = float(respuesta)
        except: r = -999999
        ok = abs(r - correcto) <= 100
        return {"correcto": ok, "respuesta_correcta": correcto, "mensaje": "Edad aproximada aceptada." if ok else "La edad no coincide con el modelo C-14.", "puntos": mision["puntos"] if ok else 0}
    if tipo in ["exacta", "no_exacta"]:
        texto = str(respuesta).lower().strip()
        esperado = mision["respuesta"]
        ok = texto == esperado
        analisis = analizar_exacta(mision["M"], mision["N"]) if tipo == "exacta" else analizar_no_exacta(mision["M"], mision["N"])
        return {"correcto": ok, "respuesta_correcta": esperado, "mensaje": "Análisis correcto." if ok else f"La respuesta esperada era: {esperado}.", "puntos": mision["puntos"] if ok else 0, "analisis": analisis}
    return {"correcto": False, "respuesta_correcta": "", "mensaje":"Tipo de misión no soportado", "puntos":0}
