import sympy as sp
from models.solver import parsear, latex_of, x, y


def verificar_potencial(M_txt, N_txt, F_txt):
    M = parsear(M_txt); N = parsear(N_txt); F = parsear(F_txt)
    Fx = sp.diff(F, x); Fy = sp.diff(F, y)
    okx = sp.simplify(Fx - M) == 0
    oky = sp.simplify(Fy - N) == 0
    return {
        'M': str(M), 'N': str(N), 'F': str(F), 'Fx': str(Fx), 'Fy': str(Fy),
        'okx': okx, 'oky': oky, 'correcto': okx and oky,
        'latex': {'M': latex_of(M), 'N': latex_of(N), 'F': latex_of(F), 'Fx': latex_of(Fx), 'Fy': latex_of(Fy)},
        'pasos': [
            '1. Se interpreta la función propuesta F(x,y).',
            '2. Se calcula F_x y se compara con M(x,y).',
            '3. Se calcula F_y y se compara con N(x,y).',
            '4. Si ambas igualdades se cumplen, la solución potencial es correcta.'
        ]
    }

def comparar_resultado(M_txt, N_txt, F_usuario_txt, F_sistema_txt):
    F_user = parsear(F_usuario_txt); F_sys = parsear(F_sistema_txt)
    equivalente = sp.simplify(F_user - F_sys) == 0
    # Permitimos diferencia por constante si la diferencia no depende de x ni y
    diff = sp.simplify(F_user - F_sys)
    equiv_const = not diff.has(x) and not diff.has(y)
    return {
        'F_usuario': str(F_user), 'F_sistema': str(F_sys), 'diferencia': str(diff),
        'correcto': bool(equivalente or equiv_const),
        'latex': {'F_usuario': latex_of(F_user), 'F_sistema': latex_of(F_sys), 'diferencia': latex_of(diff)},
        'mensaje': 'El resultado es equivalente al del sistema.' if (equivalente or equiv_const) else 'El resultado no coincide. Revisa derivadas, integrales o términos constantes.'
    }
