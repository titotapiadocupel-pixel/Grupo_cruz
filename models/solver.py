import re
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr, standard_transformations, implicit_multiplication_application,
    convert_xor, function_exponentiation
)
from models.exactas import analizar_exacta, x, y
from models.no_exactas import analizar_no_exacta

# Variables simbólicas principales del proyecto
t, k, C, N0 = sp.symbols('t k C N0')
ALLOWED = {
    'x': x, 'y': y, 't': t, 'k': k, 'C': C, 'N0': N0,
    'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan, 'exp': sp.exp,
    'log': sp.log, 'ln': sp.log, 'sqrt': sp.sqrt, 'pi': sp.pi, 'E': sp.E,
    'Derivative': sp.Derivative, 'Eq': sp.Eq
}
TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application, convert_xor, function_exponentiation
)

def sugerir_entrada(texto: str):
    """Devuelve sugerencias didácticas para errores comunes al escribir expresiones."""
    tips = []
    if '^' in texto:
        tips.append('En Python/SymPy las potencias se escriben con **. Ejemplo: x**2, no x^2.')
    if re.search(r'\bsen\s*\(', texto, re.I):
        tips.append('En SymPy se usa sin(x), no sen(x).')
    if re.search(r'\bcoseno\s*\(', texto, re.I):
        tips.append('Usa cos(x) para coseno.')
    if re.search(r'\bln\s*\(', texto, re.I):
        tips.append('ln(x) se acepta como alias, pero internamente SymPy usa log(x).')
    if re.search(r'\d+[a-zA-Z]|[a-zA-Z]\d', texto.replace('exp','').replace('sin','').replace('cos','')):
        tips.append('Recuerda que la multiplicación explícita es más clara: 2*x*y en lugar de 2xy.')
    if texto.count('(') != texto.count(')'):
        tips.append('Revisa los paréntesis: parece que falta abrir o cerrar alguno.')
    return tips

def parsear(texto: str):
    if texto is None or not str(texto).strip():
        raise ValueError('La expresión está vacía.')
    texto = str(texto).strip().replace('sen(', 'sin(')
    return parse_expr(texto, local_dict=ALLOWED, transformations=TRANSFORMATIONS, evaluate=True)

def latex_of(value):
    try:
        return sp.latex(value)
    except Exception:
        return str(value)

def verificar_potencial(F_expr, M_expr, N_expr):
    """Verifica si F_x=M y F_y=N."""
    vx = sp.simplify(sp.diff(F_expr, x) - M_expr) == 0
    vy = sp.simplify(sp.diff(F_expr, y) - N_expr) == 0
    return vx and vy, vx, vy

def resolver_exacta_obj(M, N):
    F_parcial = sp.integrate(M, x)
    dF_dy = sp.diff(F_parcial, y)
    g_prima = sp.simplify(N - dF_dy)
    g = sp.integrate(g_prima, y)
    solucion = sp.simplify(F_parcial + g)
    ok, vx, vy = verificar_potencial(solucion, M, N)
    return F_parcial, dF_dy, g_prima, g, solucion, ok, vx, vy

def analizar_mn(M_txt, N_txt):
    tips = sugerir_entrada(M_txt) + sugerir_entrada(N_txt)
    M = parsear(M_txt)
    N = parsear(N_txt)
    dM_dy = sp.diff(M, y)
    dN_dx = sp.diff(N, x)
    es_exacta = sp.simplify(dM_dy - dN_dx) == 0
    data = {
        'M': str(M), 'N': str(N), 'dM_dy': str(dM_dy), 'dN_dx': str(dN_dx),
        'es_exacta': es_exacta, 'factor': None, 'variable': None,
        'nuevo_M': None, 'nuevo_N': None, 'solucion': None,
        'verificacion': None, 'tips_entrada': tips,
        'latex': {'M': latex_of(M), 'N': latex_of(N), 'dM_dy': latex_of(dM_dy), 'dN_dx': latex_of(dN_dx), 'solucion': None, 'factor': None},
        'pasos_detallados': []
    }
    pasos = [
        '1. Se reconoce la ecuación en la forma M(x,y)dx + N(x,y)dy = 0.',
        f'2. Se identifica M(x,y) = {M} y N(x,y) = {N}.',
        f'3. Se calcula la derivada parcial de M respecto a y: M_y = {dM_dy}.',
        f'4. Se calcula la derivada parcial de N respecto a x: N_x = {dN_dx}.',
        '5. Se comparan ambas derivadas parciales para decidir el método.'
    ]
    if es_exacta:
        F_parcial, dF_dy, g_prima, g, solucion, ok, vx, vy = resolver_exacta_obj(M, N)
        data['solucion'] = str(solucion)
        data['latex']['solucion'] = latex_of(solucion)
        data['verificacion'] = {'correcta': ok, 'Fx_igual_M': vx, 'Fy_igual_N': vy, 'Fx': str(sp.diff(solucion,x)), 'Fy': str(sp.diff(solucion,y)), 'latex_Fx': latex_of(sp.diff(solucion,x)), 'latex_Fy': latex_of(sp.diff(solucion,y))}
        pasos += [
            '6. Como M_y y N_x son iguales, la ecuación es exacta.',
            f'7. Se integra M respecto a x: F_parcial = {F_parcial}.',
            f'8. Se deriva esa expresión respecto a y: ∂F_parcial/∂y = {dF_dy}.',
            f'9. Se compara con N y se calcula g\'(y) = N - ∂F_parcial/∂y = {g_prima}.',
            f'10. Se integra g\'(y): g(y) = {g}.',
            f'11. La función potencial es F(x,y) = {solucion}.',
            '12. Se verifica que F_x = M y F_y = N; por tanto, la solución es consistente.' if ok else '12. Advertencia: la verificación simbólica no confirmó totalmente el resultado.'
        ]
        data['pasos_detallados'] = pasos
        return data
    # No exacta: intenta factor integrante simple con explicación
    pasos.append('6. Como M_y y N_x son diferentes, la ecuación no es exacta directamente.')
    # factor x
    try:
        fx = sp.simplify((dM_dy - dN_dx) / N)
        pasos.append(f'7. Se prueba factor integrante dependiente de x con f(x)=(M_y-N_x)/N = {fx}.')
        if not fx.has(y):
            mu = sp.simplify(sp.exp(sp.integrate(fx, x)))
            nM, nN = sp.simplify(mu*M), sp.simplify(mu*N)
            if sp.simplify(sp.diff(nM,y)-sp.diff(nN,x)) == 0:
                F_parcial, dF_dy, g_prima, g, solucion, ok, vx, vy = resolver_exacta_obj(nM, nN)
                data.update({'factor':str(mu), 'variable':'x', 'nuevo_M':str(nM), 'nuevo_N':str(nN), 'solucion':str(solucion)})
                data['latex'].update({'factor': latex_of(mu), 'solucion': latex_of(solucion), 'nuevo_M': latex_of(nM), 'nuevo_N': latex_of(nN)})
                data['verificacion'] = {'correcta': ok, 'Fx_igual_M': vx, 'Fy_igual_N': vy, 'Fx': str(sp.diff(solucion,x)), 'Fy': str(sp.diff(solucion,y)), 'latex_Fx': latex_of(sp.diff(solucion,x)), 'latex_Fy': latex_of(sp.diff(solucion,y))}
                pasos += [f'8. Como esa expresión solo depende de x, se calcula μ(x)=exp(∫f(x)dx) = {mu}.', '9. Se multiplica toda la ecuación por μ(x).', f'10. Nueva M = {nM} y nueva N = {nN}.', f'11. La ecuación transformada sí es exacta y su solución es F(x,y) = {solucion}.']
                data['pasos_detallados'] = pasos
                return data
        else:
            pasos.append('8. Ese intento no sirve como μ(x), porque la expresión también depende de y.')
    except Exception as e:
        pasos.append(f'7. No se pudo aplicar el criterio de μ(x): {e}.')
    # factor y
    try:
        fy = sp.simplify((dN_dx - dM_dy) / M)
        pasos.append(f'8. Se prueba factor integrante dependiente de y con g(y)=(N_x-M_y)/M = {fy}.')
        if not fy.has(x):
            mu = sp.simplify(sp.exp(sp.integrate(fy, y)))
            nM, nN = sp.simplify(mu*M), sp.simplify(mu*N)
            if sp.simplify(sp.diff(nM,y)-sp.diff(nN,x)) == 0:
                F_parcial, dF_dy, g_prima, g, solucion, ok, vx, vy = resolver_exacta_obj(nM, nN)
                data.update({'factor':str(mu), 'variable':'y', 'nuevo_M':str(nM), 'nuevo_N':str(nN), 'solucion':str(solucion)})
                data['latex'].update({'factor': latex_of(mu), 'solucion': latex_of(solucion), 'nuevo_M': latex_of(nM), 'nuevo_N': latex_of(nN)})
                data['verificacion'] = {'correcta': ok, 'Fx_igual_M': vx, 'Fy_igual_N': vy, 'Fx': str(sp.diff(solucion,x)), 'Fy': str(sp.diff(solucion,y)), 'latex_Fx': latex_of(sp.diff(solucion,x)), 'latex_Fy': latex_of(sp.diff(solucion,y))}
                pasos += [f'9. Como esa expresión solo depende de y, se calcula μ(y)=exp(∫g(y)dy) = {mu}.', '10. Se multiplica toda la ecuación por μ(y).', f'11. Nueva M = {nM} y nueva N = {nN}.', f'12. La ecuación transformada sí es exacta y su solución es F(x,y) = {solucion}.']
                data['pasos_detallados'] = pasos
                return data
        else:
            pasos.append('9. Ese intento no sirve como μ(y), porque la expresión también depende de x.')
    except Exception as e:
        pasos.append(f'8. No se pudo aplicar el criterio de μ(y): {e}.')
    pasos.append('10. No se encontró un factor integrante simple dependiente solo de x o solo de y. Se recomienda intentar una transformación, método numérico o dsolve().')
    data['pasos_detallados'] = pasos
    return data

def resolver_dsolve(ecuacion_txt, variable_txt='x', funcion_txt='y'):
    tips = sugerir_entrada(ecuacion_txt)
    var = ALLOWED.get(variable_txt, x)
    f = sp.Function(funcion_txt)
    local = dict(ALLOWED); local[funcion_txt] = f
    expr = ecuacion_txt.strip()
    if '=' in expr:
        left, right = expr.split('=', 1)
        eq = sp.Eq(parse_expr(left, local_dict=local, transformations=TRANSFORMATIONS), parse_expr(right, local_dict=local, transformations=TRANSFORMATIONS))
    else:
        eq = sp.Eq(parse_expr(expr, local_dict=local, transformations=TRANSFORMATIONS), 0)
    sol = sp.dsolve(eq, f(var))
    return {'ecuacion': str(eq), 'solucion': str(sol), 'latex_ecuacion': latex_of(eq), 'latex_solucion': latex_of(sol), 'tips_entrada': tips,
        'pasos': ['1. Se interpreta la ecuación diferencial ingresada por el usuario.', '2. Se construye una igualdad simbólica con Eq(...).', '3. Se aplica sympy.dsolve() para intentar encontrar una solución analítica.', '4. Se convierte el resultado a LaTeX para mostrarlo con notación matemática.', '5. Si SymPy no logra resolverla, no significa que no exista solución; puede requerir otro método.']}

def calcular_c14_general(modo, porcentaje='', edad='', vida_media='5730'):
    vm = float(vida_media or 5730)
    if vm <= 0: raise ValueError('La vida media debe ser positiva.')
    kk = sp.log(2)/vm
    pasos_base = [f'1. Se usa vida media = {vm} años.', f'2. Se calcula k = ln(2)/vida_media = {float(kk.evalf()):.10f}.']
    if modo == 'edad':
        p = float(porcentaje)/100
        if p <= 0 or p > 1: raise ValueError('El porcentaje debe estar entre 0 y 100.')
        tt = -sp.log(p)/kk
        verif = sp.exp(-kk*tt)*100
        return {'modo':'edad','resultado':round(float(tt.evalf()),2),'unidad':'años','latex':latex_of(tt),'interpretacion':f'La edad aproximada es {round(float(tt.evalf()),2)} años.', 'verificacion': round(float(verif.evalf()),4), 'pasos': pasos_base + [f'3. Se convierte el porcentaje a proporción: p={p}.', '4. Se despeja t en p=e^(-kt): t=-ln(p)/k.', '5. Se verifica sustituyendo t para recuperar el porcentaje inicial.']}
    if modo == 'porcentaje':
        tt = float(edad)
        p = sp.exp(-kk*tt)*100
        return {'modo':'porcentaje','resultado':round(float(p.evalf()),4),'unidad':'%','latex':latex_of(p),'interpretacion':f'Después de {tt} años queda aproximadamente {round(float(p.evalf()),4)}% de C-14.', 'pasos': pasos_base + [f'3. Se sustituye t={tt} en N(t)/N0=e^(-kt).', '4. Se multiplica por 100 para obtener porcentaje.']}
    if modo == 'comparar':
        # Edad 1 y edad 2 por porcentaje
        raise ValueError('Modo comparar se maneja desde la página Carbono-14.')
    raise ValueError('Modo no soportado.')
