import sympy as sp
from models.exactas import analizar_exacta, x, y

def analizar_no_exacta(M_txt, N_txt):
    M = sp.sympify(M_txt)
    N = sp.sympify(N_txt)
    dM_dy = sp.diff(M, y)
    dN_dx = sp.diff(N, x)
    es_exacta = sp.simplify(dM_dy - dN_dx) == 0
    resultado = {
        "M": str(M), "N": str(N), "dM_dy": str(dM_dy), "dN_dx": str(dN_dx),
        "es_exacta": es_exacta, "factor": None, "variable": None, "nuevo_M": None, "nuevo_N": None, "solucion": None,
        "justificacion": "Las ecuaciones no exactas no cumplen la condición ∂M/∂y = ∂N/∂x. Un factor integrante puede transformar el modelo en una ecuación exacta."
    }
    if es_exacta:
        resultado["solucion"] = analizar_exacta(str(M), str(N)).get("solucion")
        return resultado
    # factor dependiente de x
    try:
        fx = sp.simplify((dM_dy - dN_dx) / N)
        if not fx.has(y):
            mu = sp.simplify(sp.exp(sp.integrate(fx, x)))
            nM, nN = sp.simplify(mu*M), sp.simplify(mu*N)
            if analizar_exacta(str(nM), str(nN))["es_exacta"]:
                sol = analizar_exacta(str(nM), str(nN))["solucion"]
                resultado.update({"factor": str(mu), "variable": "x", "nuevo_M": str(nM), "nuevo_N": str(nN), "solucion": sol})
                return resultado
    except Exception: pass
    # factor dependiente de y
    try:
        fy = sp.simplify((dN_dx - dM_dy) / M)
        if not fy.has(x):
            mu = sp.simplify(sp.exp(sp.integrate(fy, y)))
            nM, nN = sp.simplify(mu*M), sp.simplify(mu*N)
            if analizar_exacta(str(nM), str(nN))["es_exacta"]:
                sol = analizar_exacta(str(nM), str(nN))["solucion"]
                resultado.update({"factor": str(mu), "variable": "y", "nuevo_M": str(nM), "nuevo_N": str(nN), "solucion": sol})
                return resultado
    except Exception: pass
    return resultado
