TALLER_EJERCICIOS = [
    {
        'id': 1,
        'titulo': 'Crecimiento poblacional proporcional',
        'modelo': r'\frac{dP}{dt}=kP',
        'referencia': 'Zill, cap. 1.3, dinámica poblacional, pp. 20-21.',
        'enunciado': 'Una comunidad tiene 500 habitantes y después de 4 años tiene 900. Modele P(t), determine la función y calcule P(8).',
        'variables': 'P(t): población; k: constante de crecimiento; t: tiempo en años.',
        'solucion': 'P(t)=500e^{kt}. Con P(4)=900: k=ln(900/500)/4. Entonces P(8)=500e^{8k}=1620 habitantes aproximadamente.',
        'codigo': "from sympy import symbols, log, exp\nt=symbols('t')\nk=log(900/500)/4\nP=500*exp(k*t)\nprint(P.subs(t,8).evalf())"
    },
    {
        'id': 2,
        'titulo': 'Decaimiento radiactivo',
        'modelo': r'\frac{dA}{dt}=kA,\quad k<0',
        'referencia': 'Zill, cap. 1.3, decaimiento radiactivo, p. 21.',
        'enunciado': 'Una sustancia inicia con 100 g y después de 5 horas quedan 60 g. Modele, encuentre A(t) y determine la vida media.',
        'variables': 'A(t): cantidad restante; k: constante de decaimiento; t: horas.',
        'solucion': 'A(t)=100e^{kt}. Con A(5)=60: k=ln(0.6)/5. La vida media es T=ln(0.5)/k ≈ 6.79 horas.',
        'codigo': "from sympy import symbols, log, exp\nt=symbols('t')\nk=log(0.6)/5\nvida_media=log(0.5)/k\nprint(vida_media.evalf())"
    },
    {
        'id': 3,
        'titulo': 'Enfriamiento de Newton',
        'modelo': r'\frac{dT}{dt}=k(T-T_m)',
        'referencia': 'Zill, cap. 1.3, ley de enfriamiento/calentamiento de Newton, p. 21.',
        'enunciado': 'Un objeto está en ambiente de 20°C. Inicialmente está a 80°C y a los 10 minutos está a 50°C. Halle T(t) y T(20).',
        'variables': 'T(t): temperatura; Tm=20; k: constante térmica; t: minutos.',
        'solucion': 'T(t)=20+60e^{kt}. Con T(10)=50: e^{10k}=1/2, k=ln(1/2)/10. Entonces T(20)=35°C.',
        'codigo': "from sympy import symbols, log, exp\nt=symbols('t')\nk=log(1/2)/10\nT=20+60*exp(k*t)\nprint(T.subs(t,20).evalf())"
    },
    {
        'id': 4,
        'titulo': 'Mezclas en tanque',
        'modelo': r'\frac{dA}{dt}=R_{entra}-R_{sale}',
        'referencia': 'Zill, cap. 1.3, mezclas, pp. 22-23.',
        'enunciado': 'Un tanque tiene 100 L de agua con 10 kg de sal. Entra agua salada con 0.5 kg/L a 5 L/min y sale a la misma razón. Determine A(t) y el límite.',
        'variables': 'A(t): kg de sal; volumen constante=100 L.',
        'solucion': 'Entrada=2.5 kg/min. Salida=(A/100)5=A/20. Entonces A’=2.5-A/20. Solución: A(t)=50-40e^{-t/20}. Límite: 50 kg.',
        'codigo': "from sympy import symbols, exp, oo, limit\nt=symbols('t')\nA=50-40*exp(-t/20)\nprint(limit(A,t,oo))"
    },
    {
        'id': 5,
        'titulo': 'Interés compuesto continuo',
        'modelo': r'\frac{dS}{dt}=rS',
        'referencia': 'Zill, cap. 1.3, crecimiento e interés compuesto continuo, p. 21.',
        'enunciado': 'Una inversión inicial de $2000 crece al 6% anual compuesto continuamente. Modele y calcule el monto en 5 años.',
        'variables': 'S(t): capital; r=0.06; t: años.',
        'solucion': 'S(t)=2000e^{0.06t}. En 5 años: S(5)=2000e^{0.3} ≈ 2699.72.',
        'codigo': "from sympy import symbols, exp\nt=symbols('t')\nS=2000*exp(0.06*t)\nprint(S.subs(t,5).evalf())"
    },
    {
        'id': 6,
        'titulo': 'Absorción o eliminación de medicamento',
        'modelo': r'\frac{dC}{dt}=kC,\quad k<0',
        'referencia': 'Zill, cap. 1.3, vida media en sistemas biológicos, p. 21.',
        'enunciado': 'La concentración inicia en 80 mg y luego de 4 horas quedan 50 mg. Encuentre C(t) y cuándo quedan 20 mg.',
        'variables': 'C(t): concentración; k: constante de eliminación; t: horas.',
        'solucion': 'C(t)=80e^{kt}. Con C(4)=50: k=ln(50/80)/4. Para C=20: t=ln(20/80)/k ≈ 11.80 h.',
        'codigo': "from sympy import log\nk=log(50/80)/4\ntiempo=log(20/80)/k\nprint(tiempo.evalf())"
    },
    {
        'id': 7,
        'titulo': 'Crecimiento con entrada constante',
        'modelo': r'\frac{dP}{dt}=kP+50',
        'referencia': 'Zill, cap. 1.2-1.3, PVI y modelos de crecimiento, pp. 13-21.',
        'enunciado': 'Una población crece proporcionalmente a su tamaño y recibe 50 individuos por año. Modele y encuentre la solución general.',
        'variables': 'P(t): población; k: crecimiento proporcional; 50: entrada constante.',
        'solucion': 'La ecuación lineal es P’−kP=50. Si k≠0: P(t)=Ce^{kt}-50/k. Con P(0)=100: C=100+50/k.',
        'codigo': "from sympy import symbols, Function, Eq, dsolve\nt,k=symbols('t k')\nP=Function('P')\nprint(dsolve(Eq(P(t).diff(t), k*P(t)+50)))"
    },
    {
        'id': 8,
        'titulo': 'Descarga de capacitor RC',
        'modelo': r'\frac{dq}{dt}=-\frac{1}{RC}q',
        'referencia': 'Zill, cap. 1.3, circuitos en serie, p. 24.',
        'enunciado': 'En un circuito RC, q(0)=10 C, R=4 Ω y C=2 F. Determine q(t) y el tiempo cuando q=2 C.',
        'variables': 'q(t): carga; R: resistencia; C: capacitancia.',
        'solucion': 'q(t)=10e^{-t/8}. Para q=2: 2=10e^{-t/8}, entonces t=8ln(5) ≈ 12.88 s.',
        'codigo': "from sympy import log\ntiempo=8*log(5)\nprint(tiempo.evalf())"
    },
    {
        'id': 9,
        'titulo': 'Caída con resistencia del aire',
        'modelo': r'\frac{dv}{dt}=g-kv',
        'referencia': 'Zill, cap. 1.3, cuerpos en caída y resistencia del aire, pp. 24-25.',
        'enunciado': 'La velocidad satisface v’=g−kv. Identifique el tipo de ecuación y determine la velocidad límite.',
        'variables': 'v(t): velocidad; g: gravedad; k: constante de resistencia.',
        'solucion': 'Es una ecuación diferencial lineal de primer orden. La velocidad límite ocurre cuando v’=0: v_lim=g/k.',
        'codigo': "from sympy import symbols, solve, Eq\ng,k,v=symbols('g k v')\nprint(solve(Eq(g-k*v,0),v))"
    },
    {
        'id': 10,
        'titulo': 'Intensidad de luz',
        'modelo': r'\frac{dI}{dx}=kI,\quad k<0',
        'referencia': 'Zill, cap. 1.3, una misma ED puede modelar fenómenos distintos, p. 21.',
        'enunciado': 'La intensidad disminuye proporcionalmente. A 5 m queda el 70% de la inicial. Modele y calcule I(10).',
        'variables': 'I(x): intensidad; x: distancia; k: constante de atenuación.',
        'solucion': 'I(x)=I0e^{kx}. Con I(5)=0.7I0: k=ln(0.7)/5. Entonces I(10)=I0(0.7)^2=0.49I0.',
        'codigo': "from sympy import log, exp\nk=log(0.7)/5\nprint(exp(k*10).evalf())"
    },
]


GRAFICAS_TALLER = {
    1: 'grafica_poblacion.png',
    2: 'grafica_c14.png',
    3: 'grafica_enfriamiento.png',
    4: 'grafica_mezclas.png',
    5: 'grafica_poblacion.png',
    6: 'grafica_c14.png',
    8: 'grafica_capacitor.png',
    9: 'grafica_no_exacta_campo.png',
    10: 'grafica_c14.png',
}
for _e in TALLER_EJERCICIOS:
    _e['grafica'] = GRAFICAS_TALLER.get(_e['id'], 'grafica_exacta_potencial.png')
