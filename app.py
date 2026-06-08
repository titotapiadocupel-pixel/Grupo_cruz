import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory, Response
from werkzeug.utils import secure_filename
from config import Config
from models.db import init_db, guardar_historial, obtener_historial, guardar_calculo_carbono14, crear_notificacion, obtener_notificaciones, marcar_notificaciones_leidas, execute
from models.user import crear_usuario, validar_login, buscar_por_id, actualizar_perfil, cambiar_credenciales, sumar_puntos
from models.auth import crear_token_recuperacion, restablecer_password
from models.carbono14 import calcular_edad_c14
from models.exactas import analizar_exacta
from models.no_exactas import analizar_no_exacta
from models.juego import MISIONES, obtener_mision, evaluar_mision
from models.sympy_lab import operar_sympy
from models.taller import TALLER_EJERCICIOS
from models.solver import analizar_mn, resolver_dsolve, calcular_c14_general
from models.progress import obtener_resumen_progreso, obtener_medallas, ERRORES_COMUNES, RUTA_APRENDIZAJE
from models.verificador import verificar_potencial, comparar_resultado
from models.examen import PREGUNTAS_EXAMEN, evaluar_examen
from models.calculadora import resolver_calculadora, EJEMPLOS_CALCULADORA
from models.biblioteca import listar_libros, obtener_temas, crear_libro, mapa_fuentes

app = Flask(__name__)
app.config.from_object(Config)
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
init_db()


def current_user():
    uid = session.get('user_id')
    return buscar_por_id(uid) if uid else None

@app.context_processor
def inject_user():
    u = current_user()
    unread = 0
    if u:
        unread = len([n for n in obtener_notificaciones(u['id_usuario'], 50) if not n.get('leida')])
    return dict(usuario_actual=u, unread_notifications=unread)


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get('user_id'):
            flash('Debes iniciar sesión para acceder a este módulo.', 'warning')
            return redirect(url_for('login'))
        return fn(*args, **kwargs)
    return wrapper

@app.route('/uploads/perfiles/<path:filename>')
def perfil_upload(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = validar_login(request.form['login'], request.form['password'])
        if user:
            session['user_id'] = user['id_usuario']
            flash('Inicio de sesión exitoso.', 'success')
            guardar_historial(user['id_usuario'], 'Login', 'Inicio de sesión en la plataforma', 'Autenticación')
            return redirect(url_for('perfil'))
        flash('Credenciales incorrectas.', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        try:
            if request.form['password'] != request.form['confirm_password']:
                raise ValueError('Las contraseñas no coinciden.')
            uid = crear_usuario(request.form['nombre'], request.form['apellido'], request.form['correo'], request.form['usuario'], request.form['password'])
            session['user_id'] = uid
            flash('Cuenta creada correctamente.', 'success')
            return redirect(url_for('perfil'))
        except Exception as e:
            flash(f'No se pudo registrar: {e}', 'danger')
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear(); flash('Sesión cerrada correctamente.', 'info'); return redirect(url_for('index'))

@app.route('/perfil')
@login_required
def perfil():
    return render_template('perfil.html', user=current_user())

@app.route('/editar-perfil', methods=['GET','POST'])
@login_required
def editar_perfil():
    u = current_user()
    if request.method == 'POST':
        foto_name = None
        foto = request.files.get('foto')
        if foto and foto.filename:
            ext = os.path.splitext(foto.filename)[1].lower()
            if ext not in ['.png','.jpg','.jpeg','.webp']:
                flash('Formato de imagen no permitido.', 'danger'); return redirect(url_for('editar_perfil'))
            foto_name = f"user_{u['id_usuario']}_{secure_filename(foto.filename)}"
            foto.save(os.path.join(app.config['UPLOAD_FOLDER'], foto_name))
        actualizar_perfil(u['id_usuario'], request.form['nombre'], request.form['apellido'], request.form.get('biografia',''), request.form.get('institucion',''), request.form.get('nivel_academico',''), request.form.get('tema_favorito',''), foto_name)
        guardar_historial(u['id_usuario'], 'Editar perfil', 'Actualización de datos personales', 'Perfil')
        flash('Perfil actualizado.', 'success')
        return redirect(url_for('perfil'))
    return render_template('editar_perfil.html', user=u)

@app.route('/cambiar-credenciales', methods=['GET','POST'])
@login_required
def cambiar_credenciales_view():
    u = current_user()
    if request.method == 'POST':
        try:
            nueva = request.form.get('nueva_password') or None
            confirmar = request.form.get('confirmar_password') or None
            if nueva and nueva != confirmar: raise ValueError('La nueva contraseña no coincide con la confirmación.')
            cambiar_credenciales(u['id_usuario'], request.form['usuario'], request.form['correo'], request.form['password_actual'], nueva)
            guardar_historial(u['id_usuario'], 'Credenciales', 'Cambio de usuario, correo o contraseña', 'Seguridad')
            flash('Credenciales actualizadas.', 'success')
            return redirect(url_for('perfil'))
        except Exception as e: flash(str(e), 'danger')
    return render_template('cambiar_credenciales.html', user=u)

@app.route('/recuperar-password', methods=['GET','POST'])
def recuperar_password():
    token = None
    if request.method == 'POST':
        token = crear_token_recuperacion(request.form['login'])
        flash('Si el usuario existe, se generó un enlace de recuperación. En modo académico se muestra aquí mismo.', 'info')
    return render_template('recuperar_password.html', token=token)

@app.route('/reset-password/<token>', methods=['GET','POST'])
def reset_password(token):
    if request.method == 'POST':
        try:
            if request.form['password'] != request.form['confirm_password']:
                raise ValueError('Las contraseñas no coinciden.')
            restablecer_password(token, request.form['password'])
            flash('Contraseña restablecida correctamente.', 'success')
            return redirect(url_for('login'))
        except Exception as e: flash(str(e), 'danger')
    return render_template('reset_password.html', token=token)

@app.route('/teoria')
def teoria(): return render_template('teoria.html')


@app.route('/derivadas')
def derivadas():
    return render_template('derivadas.html')

@app.route('/integrales')
def integrales():
    return render_template('integrales.html')

@app.route('/biblioteca', methods=['GET','POST'])
def biblioteca():
    if request.method == 'POST':
        if not session.get('user_id'):
            flash('Debes iniciar sesión para añadir libros a la biblioteca.', 'warning')
            return redirect(url_for('login'))
        try:
            crear_libro(request.form, request.files.get('archivo_pdf'), session.get('user_id'))
            guardar_historial(session['user_id'], 'Biblioteca', f"Añadió el libro: {request.form.get('titulo','Sin título')}", 'Biblioteca')
            crear_notificacion(session['user_id'], 'Libro añadido', f"Se agregó {request.form.get('titulo','un nuevo PDF')} a la biblioteca.", 'success')
            flash('Libro agregado correctamente a la biblioteca.', 'success')
            return redirect(url_for('biblioteca'))
        except Exception as e:
            flash(f'No se pudo agregar el libro: {e}', 'danger')
    q = request.args.get('q','').strip()
    tema = request.args.get('tema','').strip()
    libros = listar_libros(q, tema)
    temas = obtener_temas()
    return render_template('biblioteca.html', libros=libros, temas=temas, q=q, tema=tema, mapa=mapa_fuentes())


@app.route('/biblioteca-inteligente')
def biblioteca_inteligente():
    return render_template('biblioteca_inteligente.html')

@app.route('/graficas')
def graficas():
    return render_template('graficas.html')


@app.route('/calculadora', methods=['GET','POST'])
def calculadora():
    resultado = None
    operacion = request.form.get('operacion', 'resolver')
    entrada = request.form.get('entrada', '')
    variable = request.form.get('variable', 'x')
    limite_a = request.form.get('limite_a', '')
    limite_b = request.form.get('limite_b', '')
    if request.method == 'POST':
        try:
            resultado = resolver_calculadora(operacion, entrada, variable, limite_a, limite_b)
            if session.get('user_id'):
                guardar_historial(session['user_id'], 'Calculadora simbólica', f'Operación: {operacion}', 'Herramientas')
        except Exception as e:
            flash(f'No se pudo resolver. Revisa la escritura matemática: {e}', 'danger')
    return render_template('calculadora.html', resultado=resultado, operacion=operacion, entrada=entrada, variable=variable, limite_a=limite_a, limite_b=limite_b, ejemplos=EJEMPLOS_CALCULADORA)

@app.route('/solver', methods=['GET','POST'])
def solver():
    resultado = None
    tipo = 'mn'
    if request.method == 'POST':
        tipo = request.form.get('tipo', 'mn')
        try:
            if tipo == 'mn':
                resultado = analizar_mn(request.form.get('M',''), request.form.get('N',''))
            elif tipo == 'dsolve':
                resultado = resolver_dsolve(request.form.get('ecuacion',''), request.form.get('variable','x'), request.form.get('funcion','y'))
            elif tipo == 'c14':
                resultado = calcular_c14_general(request.form.get('modo_c14','edad'), request.form.get('porcentaje',''), request.form.get('edad',''), request.form.get('vida_media','5730'))
            if session.get('user_id'):
                guardar_historial(session['user_id'], 'Solver diferencial', f'Tipo: {tipo}', 'Solver')
        except Exception as e:
            flash(f'No se pudo resolver: {e}', 'danger')
    return render_template('solver.html', resultado=resultado, tipo=tipo)




@app.route('/guia-uso')
def guia_uso():
    return render_template('guia_uso.html', ruta=RUTA_APRENDIZAJE)

@app.route('/errores-comunes')
def errores_comunes():
    return render_template('errores_comunes.html', errores=ERRORES_COMUNES)

@app.route('/progreso')
@login_required
def progreso():
    resumen = obtener_resumen_progreso(session['user_id'])
    medallas = obtener_medallas(resumen)
    return render_template('progreso.html', resumen=resumen, medallas=medallas)

@app.route('/medallas')
@login_required
def medallas():
    resumen = obtener_resumen_progreso(session['user_id'])
    medallas = obtener_medallas(resumen)
    return render_template('medallas.html', resumen=resumen, medallas=medallas)

@app.route('/referencias')
def referencias():
    return render_template('referencias.html')

@app.route('/reporte')
@login_required
def reporte():
    resumen = obtener_resumen_progreso(session['user_id'])
    medallas = obtener_medallas(resumen)
    return render_template('reporte.html', resumen=resumen, medallas=medallas)

@app.route('/reporte/txt')
@login_required
def reporte_txt():
    resumen = obtener_resumen_progreso(session['user_id'])
    medallas = obtener_medallas(resumen)
    lineas = [
        'REPORTE ACADÉMICO - CHRONOCARBON WEB',
        '=====================================',
        f"Usuario: {resumen['usuario']['nombre']} {resumen['usuario']['apellido']} ({resumen['usuario']['usuario']})",
        f"Puntos totales: {resumen['usuario'].get('puntos_totales',0)}",
        f"Misiones completadas: {resumen['misiones_correctas']} de {resumen['total_misiones']}",
        f"Ejercicios/acciones registradas: {resumen['total_actividades']}",
        f"Tema más practicado: {resumen['tema_mas_practicado']}",
        '',
        'Medallas:',
    ]
    for m in medallas:
        estado = 'Ganada' if m['ganada'] else 'Pendiente'
        lineas.append(f"- {m['nombre']}: {estado} | {m['descripcion']}")
    lineas += [
        '',
        'Conclusión:',
        'El estudiante utilizó una plataforma educativa construida con Python, Flask y SymPy para estudiar ecuaciones diferenciales, Carbono-14, exactas, no exactas, teoría, gráficas y misiones interactivas.',
    ]
    contenido = '\n'.join(lineas)
    return Response(contenido, mimetype='text/plain; charset=utf-8', headers={'Content-Disposition':'attachment; filename=reporte_chronocarbon.txt'})

@app.route('/exactas', methods=['GET','POST'])
def exactas():
    resultado = None
    if request.method == 'POST':
        try:
            resultado = analizar_exacta(request.form['M'], request.form['N'])
            if session.get('user_id'): guardar_historial(session['user_id'], 'Analizar exacta', f"M={request.form['M']} | N={request.form['N']}", 'Exactas')
        except Exception as e: flash(f'Error al analizar: {e}', 'danger')
    return render_template('exactas.html', resultado=resultado)

@app.route('/no-exactas', methods=['GET','POST'])
def no_exactas():
    resultado = None
    if request.method == 'POST':
        try:
            resultado = analizar_no_exacta(request.form['M'], request.form['N'])
            if session.get('user_id'): guardar_historial(session['user_id'], 'Analizar no exacta', f"M={request.form['M']} | N={request.form['N']}", 'No exactas')
        except Exception as e: flash(f'Error al analizar: {e}', 'danger')
    return render_template('no_exactas.html', resultado=resultado)

@app.route('/carbono14', methods=['GET','POST'])
def carbono14():
    resultado = None
    if request.method == 'POST':
        try:
            modo = request.form.get('modo_c14', 'edad')
            resultado = calcular_c14_general(modo, request.form.get('porcentaje',''), request.form.get('edad',''), request.form.get('vida_media','5730'))
            resultado['nombre_muestra'] = request.form.get('nombre_muestra','Muestra analizada')
            if session.get('user_id') and modo == 'edad':
                guardar_calculo_carbono14(session['user_id'], {'edad': resultado['resultado'], 'k': '', 'porcentaje': request.form.get('porcentaje',''), 'vida_media': request.form.get('vida_media','5730'), 'interpretacion': resultado['interpretacion']}, resultado['nombre_muestra'])
                guardar_historial(session['user_id'], 'Cálculo C-14', resultado['interpretacion'], 'Carbono-14')
                crear_notificacion(session['user_id'], 'Cálculo guardado', resultado['interpretacion'], 'success')
        except Exception as e: flash(f'Error en Carbono-14: {e}', 'danger')
    return render_template('carbono14.html', resultado=resultado)


@app.route('/sympy-lab', methods=['GET','POST'])
def sympy_lab():
    resultado = None
    if request.method == 'POST':
        try:
            resultado = operar_sympy(
                request.form.get('operacion', 'derivar'),
                request.form.get('expresion', 'x**2'),
                request.form.get('variable', 'x'),
                request.form.get('limite_a', ''),
                request.form.get('limite_b', ''),
                request.form.get('ecuacion_derecha', '0'),
            )
            if session.get('user_id'):
                guardar_historial(session['user_id'], 'Laboratorio SymPy', f"{resultado['operacion']}: {resultado['expresion']}", 'SymPy')
        except Exception as e:
            flash(f'No se pudo operar con SymPy: {e}', 'danger')
    return render_template('sympy_lab.html', resultado=resultado)

@app.route('/taller')
def taller():
    return render_template('taller.html', ejercicios=TALLER_EJERCICIOS)

@app.route('/juego', methods=['GET','POST'])
@login_required
def juego():
    mision_id = int(request.args.get('mision', 1))
    mision = obtener_mision(mision_id)
    resultado = None
    if request.method == 'POST':
        respuesta = request.form['respuesta']
        resultado = evaluar_mision(mision, respuesta)
        execute("""INSERT INTO respuestas_juego(id_usuario,id_mision,respuesta_usuario,respuesta_correcta,resultado,puntos_obtenidos,uso_pista,retroalimentacion)
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s)""", (session['user_id'], mision['id'], respuesta, str(resultado['respuesta_correcta']), 'Correcto' if resultado['correcto'] else 'Incorrecto', resultado['puntos'], 0, resultado['mensaje']))
        if resultado['correcto']:
            sumar_puntos(session['user_id'], resultado['puntos'])
            crear_notificacion(session['user_id'], 'Misión completada', f"Ganaste {resultado['puntos']} puntos en {mision['titulo']}", 'success')
            flash(f"Misión completada. +{resultado['puntos']} puntos.", 'success')
        else:
            crear_notificacion(session['user_id'], 'Misión fallida', resultado['mensaje'], 'danger')
            flash(resultado['mensaje'], 'danger')
        guardar_historial(session['user_id'], 'Juego', f"Misión {mision['titulo']}: {resultado['mensaje']}", 'Juego')
    return render_template('juego.html', mision=mision, misiones=MISIONES, resultado=resultado)

@app.route('/historial')
@login_required
def historial(): return render_template('historial.html', historial=obtener_historial(session['user_id']))

@app.route('/notificaciones')
@login_required
def notificaciones():
    notis = obtener_notificaciones(session['user_id'], 100)
    marcar_notificaciones_leidas(session['user_id'])
    return render_template('notificaciones.html', notificaciones=notis)

@app.route('/acerca')
def acerca(): return render_template('acerca.html')

@app.route('/sympy-info')
def sympy_info():
    return render_template('sympy_info.html')

@app.route('/para-que-sirve')
def para_que_sirve():
    return render_template('para_que_sirve.html')

@app.route('/antes-sympy')
def antes_sympy():
    return render_template('antes_sympy.html')

@app.route('/glosario')
def glosario():
    return render_template('glosario.html')

@app.route('/preguntas-frecuentes')
def preguntas_frecuentes():
    return render_template('preguntas_frecuentes.html')

@app.route('/verificador', methods=['GET','POST'])
def verificador():
    resultado = None
    if request.method == 'POST':
        try:
            resultado = verificar_potencial(request.form.get('M',''), request.form.get('N',''), request.form.get('F',''))
            if session.get('user_id'):
                guardar_historial(session['user_id'], 'Verificador de solución', 'Verificación de función potencial', 'Verificador')
        except Exception as e:
            flash(f'No se pudo verificar: {e}', 'danger')
    return render_template('verificador.html', resultado=resultado)

@app.route('/comparador', methods=['GET','POST'])
def comparador():
    resultado = None
    if request.method == 'POST':
        try:
            resultado = comparar_resultado(request.form.get('M',''), request.form.get('N',''), request.form.get('F_usuario',''), request.form.get('F_sistema',''))
            if session.get('user_id'):
                guardar_historial(session['user_id'], 'Comparador humano vs SymPy', 'Comparación de solución manual', 'Comparador')
        except Exception as e:
            flash(f'No se pudo comparar: {e}', 'danger')
    return render_template('comparador.html', resultado=resultado)

@app.route('/modo-examen', methods=['GET','POST'])
def modo_examen():
    resultado = None
    if request.method == 'POST':
        resultado = evaluar_examen(request.form)
        if session.get('user_id'):
            guardar_historial(session['user_id'], 'Modo examen', f"Puntaje: {resultado['puntos']}/100", 'Evaluación')
    return render_template('modo_examen.html', preguntas=PREGUNTAS_EXAMEN, resultado=resultado)



# ==============================
# RUTAS FINALES DE APOYO ACADÉMICO
# ==============================

@app.route('/manual')
def manual():
    return render_template('manual.html')

@app.route('/modo-profesor')
def modo_profesor():
    return render_template('modo_profesor.html')

@app.route('/pruebas')
def pruebas():
    pruebas_data = [
        {'modulo':'Exactas','entrada':'M=2*x*y+3, N=x**2+4*y','esperado':'La ecuación es exacta y se obtiene F(x,y)=x**2*y+3*x+2*y**2','valida':'Criterio M_y=N_x y función potencial'},
        {'modulo':'No exactas','entrada':'M=y, N=2*x','esperado':'La ecuación no es exacta inicialmente','valida':'Comparación de derivadas parciales'},
        {'modulo':'Carbono-14','entrada':'Porcentaje restante = 50%, vida media = 5730','esperado':'Edad aproximada = 5730 años','valida':'Modelo de decaimiento exponencial'},
        {'modulo':'Calculadora','entrada':'derivar x**2','esperado':'2*x','valida':'Derivación simbólica con SymPy'},
        {'modulo':'Integrales','entrada':'integrar x**2','esperado':'x**3/3 + C','valida':'Integración simbólica'},
        {'modulo':'Validador','entrada':'2xy + x^2 + sen(x)','esperado':'Sugerencias de escritura para SymPy','valida':'Corrección de sintaxis matemática'}
    ]
    return render_template('pruebas.html', pruebas=pruebas_data)

@app.route('/metodos')
def metodos():
    metodos_data = [
        {'nombre':'Derivadas simbólicas','estado':'Disponible','badge':'bg-success','lib':'SymPy','obs':'Permite derivadas ordinarias y parciales.'},
        {'nombre':'Integrales simbólicas','estado':'Disponible','badge':'bg-success','lib':'SymPy','obs':'Útil para exactas, tablas básicas y práctica.'},
        {'nombre':'Ecuaciones exactas','estado':'Disponible','badge':'bg-success','lib':'SymPy','obs':'Verifica M_y=N_x y construye función potencial.'},
        {'nombre':'Ecuaciones no exactas','estado':'Disponible','badge':'bg-success','lib':'SymPy','obs':'Busca factores integrantes simples μ(x) o μ(y).'},
        {'nombre':'Carbono-14','estado':'Disponible','badge':'bg-success','lib':'SymPy + Matplotlib','obs':'Calcula edad o porcentaje y muestra interpretación.'},
        {'nombre':'Gráficas','estado':'Disponible','badge':'bg-success','lib':'Matplotlib + NumPy','obs':'Visualiza modelos de crecimiento, decaimiento y curvas.'},
        {'nombre':'dsolve','estado':'Disponible con límites','badge':'bg-warning text-dark','lib':'SymPy','obs':'Intenta resolver EDO compatibles, pero no todas tienen solución cerrada.'},
        {'nombre':'Métodos numéricos','estado':'Base instalada','badge':'bg-info text-dark','lib':'SciPy','obs':'Queda listo para ampliar con Euler, Runge-Kutta o solve_ivp.'},
        {'nombre':'Análisis de progreso','estado':'Base instalada','badge':'bg-info text-dark','lib':'pandas','obs':'Útil para reportes, tablas e indicadores del usuario.'},
        {'nombre':'IA para fotos','estado':'Futuro','badge':'bg-secondary','lib':'TensorFlow / PyTorch','obs':'Reconocimiento de ejercicios desde imágenes en una versión posterior.'}
    ]
    return render_template('metodos.html', metodos=metodos_data)

@app.route('/reporte-imprimir')
def reporte_imprimir():
    resumen = None
    if session.get('user_id'):
        try:
            resumen = obtener_resumen_progreso(session['user_id'])
        except Exception:
            resumen = None
    return render_template('reporte_imprimir.html', resumen=resumen)

@app.route('/estadisticas')
def estadisticas():
    # Datos reales si hay sesión; si no, una vista de ejemplo para sustentación.
    cards = []
    tabla = []
    if session.get('user_id'):
        try:
            resumen = obtener_resumen_progreso(session['user_id'])
            cards = [
                {'titulo':'Actividades','valor':resumen.get('total_actividades',0),'descripcion':'Registros guardados en historial.'},
                {'titulo':'Puntos','valor':resumen.get('usuario',{}).get('puntos_totales',0),'descripcion':'Puntaje acumulado.'},
                {'titulo':'Misiones','valor':f"{resumen.get('misiones_correctas',0)}/{resumen.get('total_misiones',0)}",'descripcion':'Avance en el juego.'},
                {'titulo':'Tema fuerte','valor':resumen.get('tema_mas_practicado','-'),'descripcion':'Módulo con más práctica.'}
            ]
            tema = resumen.get('tema_mas_practicado','General')
            tabla = [{'tema':tema,'cantidad':resumen.get('total_actividades',0),'texto':'Tema con más registros del usuario.'}]
        except Exception:
            pass
    if not cards:
        cards = [
            {'titulo':'Exactas','valor':'4','descripcion':'Ejemplos y pruebas preparadas.'},
            {'titulo':'No exactas','valor':'3','descripcion':'Casos con diagnóstico y factor integrante.'},
            {'titulo':'C-14','valor':'2','descripcion':'Cálculo de edad y porcentaje.'},
            {'titulo':'Bibliotecas','valor':'8','descripcion':'Python científico y recursos académicos.'}
        ]
        tabla = [
            {'tema':'Exactas','cantidad':4,'texto':'Permite verificar criterio de exactitud y función potencial.'},
            {'tema':'No exactas','cantidad':3,'texto':'Permite explicar transformación con factor integrante.'},
            {'tema':'Carbono-14','cantidad':2,'texto':'Modelo aplicado de decaimiento exponencial.'},
            {'tema':'SymPy','cantidad':6,'texto':'Motor simbólico usado en cálculo, verificación y LaTeX.'}
        ]
    return render_template('estadisticas.html', cards=cards, tabla=tabla)

@app.route('/generador-ejercicios', methods=['GET','POST'])
def generador_ejercicios():
    import random
    tipo = request.form.get('tipo','exacta')
    bancos = {
        'exacta': [
            {'titulo':'Ecuación exacta básica','enunciado':'Determine si la ecuación es exacta y encuentre la función potencial.','formula':'(2xy+3)dx+(x^2+4y)dy=0','pista':'Calcula M_y y N_x. Si coinciden, integra M respecto a x.','ruta':'/exactas'},
            {'titulo':'Ecuación exacta con polinomios','enunciado':'Analice la exactitud y exprese la solución como F(x,y)=C.','formula':'(3x^2+y)dx+(x+2y)dy=0','pista':'La función potencial se completa comparando con N.','ruta':'/exactas'}
        ],
        'no_exacta': [
            {'titulo':'Ecuación no exacta inicial','enunciado':'Verifique que no es exacta e intente buscar un factor integrante simple.','formula': r'y\,dx+2x\,dy=0','pista':'Compara M_y y N_x. Luego prueba μ(x) o μ(y).','ruta':'/no-exactas'},
            {'titulo':'Transformación por factor integrante','enunciado':'Analice si la ecuación puede transformarse multiplicando por un factor.','formula':'(x+y)dx+xdy=0','pista':'No toda no exacta tiene factor simple; verifica antes de concluir.','ruta':'/no-exactas'}
        ],
        'c14': [
            {'titulo':'Datación por Carbono-14','enunciado':'Una muestra conserva el 35% de Carbono-14. Calcule su edad aproximada.','formula':'t=-\\frac{\\ln(0.35)}{\\ln(2)/5730}','pista':'Convierte el porcentaje a decimal antes de despejar.','ruta':'/carbono14'},
            {'titulo':'Vida media del Carbono-14','enunciado':'Calcule el porcentaje restante después de 11460 años.','formula':'N(t)/N_0=e^{-kt}','pista':'11460 años equivalen a dos vidas medias.','ruta':'/carbono14'}
        ],
        'derivada': [
            {'titulo':'Derivada simbólica','enunciado':'Calcule la derivada de la expresión dada.','formula':'f(x)=x^3+2x^2-5x','pista':'Deriva término a término.','ruta':'/calculadora'},
            {'titulo':'Derivada con exponencial','enunciado':'Calcule la derivada usando reglas básicas.','formula':'f(x)=e^x+x^2','pista':'La derivada de exp(x) es exp(x).','ruta':'/calculadora'}
        ],
        'integral': [
            {'titulo':'Integral básica','enunciado':'Calcule la integral indefinida.','formula':'\\int x^2 dx','pista':'Aumenta el exponente en uno y divide entre el nuevo exponente.','ruta':'/calculadora'},
            {'titulo':'Integral de función exponencial','enunciado':'Calcule la primitiva.','formula':'\\int e^x dx','pista':'La primitiva de exp(x) es exp(x)+C.','ruta':'/calculadora'}
        ]
    }
    ejercicio = random.choice(bancos.get(tipo, bancos['exacta']))
    return render_template('generador_ejercicios.html', ejercicio=ejercicio)

def _sugerencias_expresion(texto):
    import re
    sugerencias = []
    corregida = texto or ''
    if '^' in corregida:
        sugerencias.append('Usa ** para potencias. Ejemplo: x**2 en lugar de x^2.')
        corregida = corregida.replace('^','**')
    if re.search(r'\bsen\s*\(', corregida, re.I):
        sugerencias.append('En SymPy se usa sin(x), no sen(x).')
        corregida = re.sub(r'\bsen\s*\(', 'sin(', corregida, flags=re.I)
    if re.search(r'\d+[a-zA-Z]|[a-zA-Z]\d', corregida.replace('exp','').replace('sin','').replace('cos','').replace('log','')):
        sugerencias.append('Revisa multiplicaciones implícitas. Es más claro escribir 2*x*y en vez de 2xy.')
    if corregida.count('(') != corregida.count(')'):
        sugerencias.append('Revisa los paréntesis: falta abrir o cerrar alguno.')
    if 'ln(' in corregida:
        sugerencias.append('ln(x) puede entenderse como log(x), pero SymPy trabaja internamente con log(x).')
        corregida = corregida.replace('ln(', 'log(')
    return sugerencias, corregida

@app.route('/validar-expresion', methods=['GET','POST'])
def validar_expresion():
    expresion = ''
    sugerencias = []
    corregida = ''
    if request.method == 'POST':
        expresion = request.form.get('expresion','')
        sugerencias, corregida = _sugerencias_expresion(expresion)
    return render_template('validar_expresion.html', expresion=expresion, sugerencias=sugerencias, corregida=corregida)


# ==============================
# CHRONOCARBON VISUAL LAB
# ==============================
@app.route('/modelos-visuales')
def modelos_visuales():
    return render_template('modelos_visuales.html')

@app.route('/aplicaciones-reales')
def aplicaciones_reales():
    return render_template('aplicaciones_reales.html')

@app.route('/superficies-3d')
def superficies_3d():
    return render_template('superficies_3d.html')

@app.route('/campos-vectoriales')
def campos_vectoriales():
    return render_template('campos_vectoriales.html')

@app.route('/sistemas-dinamicos')
def sistemas_dinamicos():
    return render_template('sistemas_dinamicos.html')

@app.route('/laboratorio-fenomenos')
def laboratorio_fenomenos():
    return render_template('laboratorio_fenomenos.html')


if __name__ == '__main__':
    app.run(debug=True)
