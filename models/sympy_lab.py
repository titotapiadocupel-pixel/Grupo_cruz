import sympy as sp

x, y, t, k, C = sp.symbols('x y t k C')

ALLOWED_LOCALS = {
    'x': x, 'y': y, 't': t, 'k': k, 'C': C,
    'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan, 'exp': sp.exp, 'log': sp.log,
    'sqrt': sp.sqrt, 'pi': sp.pi, 'E': sp.E,
}


def parse_expr(expr_txt: str):
    return sp.sympify(expr_txt, locals=ALLOWED_LOCALS)


def as_latex(expr):
    return sp.latex(expr)


def operar_sympy(operacion: str, expresion: str, variable: str = 'x', limite_a: str = '', limite_b: str = '', ecuacion_derecha: str = '0'):
    var = ALLOWED_LOCALS.get(variable, x)
    expr = parse_expr(expresion)
    pasos = []
    resultado = None

    if operacion == 'derivar':
        resultado = sp.diff(expr, var)
        pasos = [
            f"Se interpreta la expresión como: {expr}",
            f"Se aplica diff(expr, {variable}).",
            f"Resultado simbólico: {resultado}",
        ]
    elif operacion == 'integrar':
        if limite_a != '' and limite_b != '':
            a = parse_expr(limite_a)
            b = parse_expr(limite_b)
            resultado = sp.integrate(expr, (var, a, b))
            pasos = [
                f"Se interpreta la función: {expr}",
                f"Se aplica integrate(expr, ({variable}, {a}, {b})).",
                f"Resultado de la integral definida: {resultado}",
            ]
        else:
            resultado = sp.integrate(expr, var)
            pasos = [
                f"Se interpreta la función: {expr}",
                f"Se aplica integrate(expr, {variable}).",
                f"Resultado de la integral indefinida: {resultado} + C",
            ]
    elif operacion == 'simplificar':
        resultado = sp.simplify(expr)
        pasos = [
            f"Se interpreta la expresión: {expr}",
            "Se aplica simplify(expr) para reducir expresiones equivalentes.",
            f"Resultado simplificado: {resultado}",
        ]
    elif operacion == 'expandir':
        resultado = sp.expand(expr)
        pasos = [
            f"Se interpreta la expresión: {expr}",
            "Se aplica expand(expr) para desarrollar productos y potencias.",
            f"Resultado expandido: {resultado}",
        ]
    elif operacion == 'factorizar':
        resultado = sp.factor(expr)
        pasos = [
            f"Se interpreta la expresión: {expr}",
            "Se aplica factor(expr) para expresar el resultado como producto de factores.",
            f"Resultado factorizado: {resultado}",
        ]
    elif operacion == 'resolver':
        rhs = parse_expr(ecuacion_derecha or '0')
        sol = sp.solve(sp.Eq(expr, rhs), var)
        resultado = sol
        pasos = [
            f"Se construye la ecuación: {expr} = {rhs}",
            f"Se aplica solve(Eq(expr, rhs), {variable}).",
            f"Solución: {sol}",
        ]
    elif operacion == 'latex':
        resultado = as_latex(expr)
        pasos = [
            f"Se interpreta la expresión: {expr}",
            "Se aplica latex(expr) para obtener código LaTeX.",
            f"Código LaTeX: {resultado}",
        ]
    else:
        raise ValueError('Operación no soportada.')

    return {
        'operacion': operacion,
        'expresion': str(expr),
        'resultado': str(resultado),
        'latex_entrada': as_latex(expr),
        'latex_resultado': as_latex(resultado) if operacion != 'latex' else resultado,
        'pasos': pasos,
    }
