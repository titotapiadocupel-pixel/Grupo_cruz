import sympy as sp

x, y = sp.symbols("x y")

def analizar_exacta(M_txt, N_txt):
    M = sp.sympify(M_txt)
    N = sp.sympify(N_txt)
    dM_dy = sp.diff(M, y)
    dN_dx = sp.diff(N, x)
    es_exacta = sp.simplify(dM_dy - dN_dx) == 0
    solucion = None
    pasos = []
    if es_exacta:
        F = sp.integrate(M, x)
        dF_dy = sp.diff(F, y)
        g_prima = sp.simplify(N - dF_dy)
        g = sp.integrate(g_prima, y)
        solucion = sp.simplify(F + g)
        pasos = [
            f"Se integra M respecto a x: F = {F}",
            f"Se deriva F respecto a y: ∂F/∂y = {dF_dy}",
            f"Se calcula g'(y) = N - ∂F/∂y = {g_prima}",
            f"Se integra g'(y): g(y) = {g}",
            f"Solución implícita: {solucion} = C"
        ]
    return {
        "M": str(M), "N": str(N),
        "dM_dy": str(dM_dy), "dN_dx": str(dN_dx),
        "es_exacta": es_exacta,
        "solucion": str(solucion) if solucion is not None else None,
        "pasos": pasos,
        "justificacion": "Una ecuación es exacta cuando existe una función potencial F(x,y) tal que ∂F/∂x = M y ∂F/∂y = N; por eso se compara ∂M/∂y con ∂N/∂x."
    }
