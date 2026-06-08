# ChronoCarbon Web

Proyecto educativo desarrollado principalmente en Python para aprender ecuaciones diferenciales mediante teoría, SymPy, gráficas, taller aplicado y juego por misiones.

## Tecnologías
- Python
- Flask
- SymPy
- Matplotlib
- SQLite por defecto / MySQL opcional
- HTML, CSS y JavaScript como capa visual
- LaTeX local ligero en `static/vendor/latex/`

## Módulos principales
- Inicio
- Teoría ampliada
- Derivadas básicas
- Integrales básicas
- Solver diferencial
- SymPy Lab
- Taller aplicado
- Gráficas
- Exactas
- No exactas
- Carbono-14
- Juego
- Biblioteca PDF
- Perfil, login, recuperación de contraseña e historial

## Ejecución
```powershell
cd chronocarbon_web
py -m pip install -r requirements.txt
py app.py
```

Abrir en el navegador:
```text
http://127.0.0.1:5000
```

## Documentos integrados
Los PDF base están dentro del proyecto en:
- `static/docs/zill_ecuaciones_diferenciales.pdf`
- `static/docs/secuencia_didactica_corregida.pdf`

## Observación académica
El Solver intenta resolver ecuaciones exactas, no exactas con factor integrante simple, Carbono-14 y ecuaciones con `dsolve()`. No toda ecuación diferencial tiene solución elemental; cuando no se encuentra una solución directa, el sistema lo informa de forma didáctica.

## Versión final ampliada

Esta versión incorpora mejoras adicionales para presentación académica y aprendizaje:

- Guía de uso con ruta de aprendizaje: diagnóstico, exploración, formalización y transferencia.
- Banco de errores frecuentes con causa, corrección y ejemplo.
- Panel de progreso académico del usuario.
- Medallas/logros por Carbono-14, exactas, no exactas, SymPy y taller.
- Reporte académico descargable en TXT.
- Modo explicación para el profesor en el Solver.
- Botones para copiar resultados y exportar TXT.
- Validación visual inteligente para entradas comunes de SymPy, como uso de `*` y `**`.
- Tour inicial de bienvenida.
- Imágenes limpias de misión para C-14, exactas y no exactas.

### Rutas nuevas

- `/guia-uso`
- `/errores-comunes`
- `/progreso`
- `/medallas`
- `/referencias`
- `/reporte`
- `/reporte/txt`

### Recomendación de presentación

Explicar que ChronoCarbon no es solo una calculadora. Es una plataforma educativa desarrollada con Python que integra teoría, práctica simbólica con SymPy, visualización de gráficas, LaTeX, taller aplicado, juego por misiones y seguimiento del aprendizaje.


## Versión final didáctica

Esta versión incluye además:

- Módulo **¿Para qué sirve?** para explicar aplicaciones reales.
- Módulo **SymPy en ChronoCarbon** con funciones usadas y justificación.
- Guía **Antes de usar SymPy** para evitar errores de escritura.
- **Verificador de solución**: comprueba si F_x=M y F_y=N.
- **Comparador humano vs SymPy**: compara una solución manual con una solución del sistema.
- **Carbono-14 avanzado**: calcula edad desde porcentaje y porcentaje desde edad.
- **Modo examen** con retroalimentación.
- **Glosario** y **Preguntas frecuentes**.
- LaTeX local dentro del proyecto en `static/vendor/latex/`.

Rutas nuevas:

```text
/para-que-sirve
/sympy-info
/antes-sympy
/verificador
/comparador
/glosario
/preguntas-frecuentes
/modo-examen
```

## Actualización: calculadora simbólica integrada

Se añadió el módulo `/calculadora`, inspirado en calculadoras matemáticas educativas, pero implementado dentro de ChronoCarbon con Python y SymPy.

Permite:

- Simplificar expresiones.
- Expandir productos y potencias.
- Factorizar polinomios.
- Derivar respecto a `x`, `y` o `t`.
- Integrar de forma indefinida o definida.
- Resolver ecuaciones algebraicas.
- Convertir expresiones a LaTeX.
- Mostrar pasos humanos, verificación y explicación para estudiantes.

Ruta:

```text
/calculadora
```

Ejemplos aceptados:

```text
x^2 - 5*x + 6 = 0
2xy + 3
sen(x)
(x+y)^2
sqrt(x^2 + y^2)
```

El sistema normaliza entradas frecuentes: convierte `^` en potencia, `sen(x)` en `sin(x)` y puede interpretar multiplicación implícita como `2xy`.

## Biblioteca académica editable
La ruta `/biblioteca` permite consultar los PDF base del proyecto y agregar nuevos libros. Cada registro guarda: título, autor, editorial, año, tema, descripción, uso dentro del proyecto, capítulos clave, páginas clave, palabras clave y archivo PDF.

Libros integrados en esta versión:
- Zill: ecuaciones diferenciales y modelos.
- Secuencia didáctica corregida: justificación de aprendizaje con Python/SymPy.
- Lecciones de Cálculo Integral, Universidad de Nariño.
- Purcell, Varberg y Rigdon: Cálculo diferencial e integral.
- Taller UNAB de ecuaciones exactas.
- Apuntes de diferenciales exactas y factores integrantes.
- Tema 4: Integrales, UNED.

Para añadir un PDF nuevo, inicia sesión, entra en `/biblioteca`, pulsa **Añadir nuevo libro**, carga el archivo y escribe para qué parte del proyecto sirve.



## Actualización final de apoyo académico

En esta versión agregué nuevas páginas para que el proyecto sea más fácil de presentar y usar:

- `/manual`: manual de uso paso a paso.
- `/modo-profesor`: resumen para sustentación.
- `/pruebas`: casos de prueba del sistema.
- `/metodos`: métodos matemáticos soportados.
- `/reporte-imprimir`: reporte imprimible o guardable como PDF desde el navegador.
- `/estadisticas`: vista de seguimiento académico y uso de pandas.
- `/generador-ejercicios`: generación rápida de ejercicios por tema.
- `/validar-expresion`: revisión de escritura antes de usar SymPy.

También dejé bibliotecas complementarias en `requirements_extra.txt` y un instalador para Windows llamado `instalar_bibliotecas.bat`.
