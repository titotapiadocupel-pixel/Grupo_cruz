import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
    function_exponentiation,
)

x, y, t, k, C = sp.symbols('x y t k C')

TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
    function_exponentiation,
)

ALLOWED = {
    'x': x, 'y': y, 't': t, 'k': k, 'C': C,
    'pi': sp.pi, 'E': sp.E, 'e': sp.E,
    'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan,
    'asin': sp.asin, 'acos': sp.acos, 'atan': sp.atan,
    'sqrt': sp.sqrt, 'log': sp.log, 'ln': sp.log, 'exp': sp.exp,
    'Abs': sp.Abs, 'Derivative': sp.Derivative, 'Eq': sp.Eq,
}

FUNCIONES_ES = {'sen(': 'sin(', 'tg(': 'tan(', 'ln(': 'log('}


def normalizar_entrada(texto: str):
    original = (texto or '').strip()
    limpio = original.replace('−', '-').replace('–', '-')
    sugerencias = []
    if '^' in limpio:
        sugerencias.append('Se detectó ^. En Python/SymPy la potencia correcta es **; el sistema lo convierte automáticamente.')
    if 'sen(' in limpio:
        sugerencias.append('Se detectó sen(x). En SymPy se usa sin(x); el sistema lo convierte automáticamente.')
    # detección simple de multiplicación omitida
    import re
    if re.search(r'\d[a-zA-Z]|[a-zA-Z]\d|\)[a-zA-Z]|[a-zA-Z]\(', limpio) and '*' not in limpio:
        sugerencias.append('Se detectó multiplicación implícita. SymPy puede interpretar 2xy como 2*x*y gracias al parser configurado.')
    for a, b in FUNCIONES_ES.items():
        limpio = limpio.replace(a, b)
    return original, limpio, sugerencias


def expr(texto: str):
    _, limpio, _ = normalizar_entrada(texto)
    return parse_expr(limpio, local_dict=ALLOWED, transformations=TRANSFORMATIONS, evaluate=True)


def latex(e):
    try:
        return sp.latex(e)
    except Exception:
        return str(e)


def pasos_generales(operacion, entrada):
    return [
        '1. Se lee la expresión escrita por el estudiante.',
        '2. Se normaliza la entrada: potencia, funciones trigonométricas y multiplicación implícita.',
        '3. Se convierte el texto en una expresión simbólica usando parse_expr de SymPy.',
        f'4. Se aplica la operación seleccionada: {operacion}.',
        '5. Se simplifica o verifica el resultado cuando corresponde.',
        '6. Se transforma el resultado a LaTeX para mostrarlo de forma matemática y profesional.'
    ]


def resolver_calculadora(operacion, entrada, variable='x', limite_a='', limite_b=''):
    original, limpio, sugerencias = normalizar_entrada(entrada)
    var = ALLOWED.get(variable, x)
    data = {
        'operacion': operacion,
        'entrada_original': original,
        'entrada_normalizada': limpio,
        'sugerencias': sugerencias,
        'variable': str(var),
        'pasos': [],
        'ejemplo_docente': '',
        'verificacion': None,
    }

    if operacion == 'simplificar':
        e = expr(entrada)
        r = sp.simplify(e)
        data.update({'resultado': str(r), 'latex_entrada': latex(e), 'latex_resultado': latex(r)})
        data['pasos'] = pasos_generales('simplificación algebraica', entrada)
        data['ejemplo_docente'] = 'Simplificar permite reducir una expresión a una forma equivalente más clara. Esto ayuda a comparar respuestas y detectar errores algebraicos.'

    elif operacion == 'expandir':
        e = expr(entrada)
        r = sp.expand(e)
        data.update({'resultado': str(r), 'latex_entrada': latex(e), 'latex_resultado': latex(r)})
        data['pasos'] = pasos_generales('expansión de productos o potencias', entrada)
        data['ejemplo_docente'] = 'Expandir muestra todos los términos. Es útil para evitar errores como creer que (a+b)^2 = a^2+b^2.'

    elif operacion == 'factorizar':
        e = expr(entrada)
        r = sp.factor(e)
        data.update({'resultado': str(r), 'latex_entrada': latex(e), 'latex_resultado': latex(r)})
        data['pasos'] = pasos_generales('factorización', entrada)
        data['ejemplo_docente'] = 'Factorizar expresa una suma o polinomio como producto. Sirve para resolver, simplificar y reconocer estructuras.'

    elif operacion == 'derivar':
        e = expr(entrada)
        r = sp.diff(e, var)
        data.update({'resultado': str(r), 'latex_entrada': latex(e), 'latex_resultado': latex(r)})
        data['pasos'] = [
            '1. Se identifica la función que depende de la variable seleccionada.',
            f'2. Se toma como variable de derivación: {var}.',
            '3. SymPy aplica reglas como potencia, producto, cociente y cadena.',
            '4. El resultado representa la razón de cambio instantánea.',
            '5. Se muestra el resultado en LaTeX.'
        ]
        data['verificacion'] = {'metodo': 'antiderivada parcial', 'latex': latex(sp.integrate(r, var))}
        data['ejemplo_docente'] = 'La derivada mide cambio. En ecuaciones exactas se usa para comparar derivadas parciales: M_y y N_x.'

    elif operacion == 'integrar':
        e = expr(entrada)
        if limite_a != '' and limite_b != '':
            a = expr(limite_a); b = expr(limite_b)
            r = sp.integrate(e, (var, a, b))
            data['pasos'] = [
                '1. Se identifica la función a integrar.',
                f'2. Se usa la variable {var}.',
                f'3. Como hay límites, se calcula una integral definida desde {a} hasta {b}.',
                '4. El resultado representa acumulación en ese intervalo.',
                '5. Se muestra el resultado en LaTeX.'
            ]
        else:
            r = sp.integrate(e, var)
            data['pasos'] = [
                '1. Se identifica la función a integrar.',
                f'2. Se usa la variable {var}.',
                '3. SymPy busca una antiderivada simbólica.',
                '4. Si es integral indefinida, se entiende que falta la constante + C.',
                '5. Se muestra el resultado en LaTeX.'
            ]
        data.update({'resultado': str(r), 'latex_entrada': latex(e), 'latex_resultado': latex(r)})
        data['verificacion'] = {'metodo': 'derivando el resultado', 'latex': latex(sp.diff(r, var)) if limite_a == '' else 'Integral definida: verificación por teorema fundamental.'}
        data['ejemplo_docente'] = 'La integral mide acumulación y es necesaria para construir la función potencial en ecuaciones exactas.'

    elif operacion == 'resolver':
        raw = entrada.strip()
        if '=' in raw:
            izq, der = raw.split('=', 1)
            eq = sp.Eq(expr(izq), expr(der))
        else:
            eq = sp.Eq(expr(raw), 0)
        sol = sp.solve(eq, var)
        data.update({'resultado': str(sol), 'latex_entrada': latex(eq), 'latex_resultado': latex(sol)})
        data['pasos'] = [
            '1. Se interpreta la ecuación. Si no tiene igual, se asume que la expresión es igual a cero.',
            f'2. Se selecciona la variable a despejar: {var}.',
            '3. SymPy aplica métodos algebraicos para hallar soluciones.',
            '4. Se verifican las soluciones sustituyendo en la ecuación original.',
            '5. Se muestra el conjunto de soluciones.'
        ]
        checks = []
        for s in sol:
            checks.append(sp.simplify(eq.lhs.subs(var, s) - eq.rhs.subs(var, s)))
        data['verificacion'] = {'metodo': 'sustitución de soluciones', 'latex': latex(checks)}
        data['ejemplo_docente'] = 'Resolver una ecuación significa encontrar los valores que hacen verdadera la igualdad.'

    elif operacion == 'latex':
        e = expr(entrada)
        data.update({'resultado': latex(e), 'latex_entrada': latex(e), 'latex_resultado': latex(e)})
        data['pasos'] = pasos_generales('conversión a LaTeX', entrada)
        data['ejemplo_docente'] = 'LaTeX permite que el resultado se vea como fórmula matemática profesional dentro del navegador.'

    else:
        raise ValueError('Operación no soportada.')

    return data


EJEMPLOS_CALCULADORA = [
    {'titulo': 'Derivada básica', 'operacion': 'derivar', 'entrada': 'x^3 + 2*x^2 - 5*x + 1', 'variable': 'x'},
    {'titulo': 'Integral indefinida', 'operacion': 'integrar', 'entrada': '2*x*y + 3', 'variable': 'x'},
    {'titulo': 'Expandir binomio', 'operacion': 'expandir', 'entrada': '(x+y)^2', 'variable': 'x'},
    {'titulo': 'Factorizar polinomio', 'operacion': 'factorizar', 'entrada': 'x^2 - 1', 'variable': 'x'},
    {'titulo': 'Resolver ecuación', 'operacion': 'resolver', 'entrada': 'x^2 - 5*x + 6 = 0', 'variable': 'x'},
    {'titulo': 'Formato LaTeX', 'operacion': 'latex', 'entrada': 'sqrt(x^2 + y^2)', 'variable': 'x'},
]
