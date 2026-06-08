import sympy as sp

def calcular_edad_c14(porcentaje_restante: float):
    if porcentaje_restante <= 0 or porcentaje_restante > 100:
        raise ValueError("El porcentaje debe estar entre 0 y 100")
    vida_media = 5730
    k = sp.log(2) / vida_media
    p = porcentaje_restante / 100
    edad = -sp.log(p) / k
    return {
        "porcentaje": porcentaje_restante,
        "vida_media": vida_media,
        "k": float(k.evalf()),
        "edad": round(float(edad.evalf()), 2),
        "formula": "t = -ln(p) / (ln(2)/5730)",
        "interpretacion": f"La muestra conserva {porcentaje_restante}% de C-14 y tiene una edad aproximada de {round(float(edad.evalf()), 2)} años."
    }
