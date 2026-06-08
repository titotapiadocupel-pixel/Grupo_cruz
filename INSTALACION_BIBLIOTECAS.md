# Instalación de bibliotecas en ChronoCarbon

Para dejar el proyecto listo, se recomienda instalar las bibliotecas principales y las complementarias.

## Opción 1: desde terminal

```bash
py -m pip install -r requirements.txt
py -m pip install -r requirements_extra.txt
```

## Opción 2: usando el archivo automático en Windows

Haz doble clic en:

`instalar_bibliotecas.bat`

Ese archivo instala:
- Flask
- SymPy
- Matplotlib
- NumPy
- SciPy
- pandas
- mysql-connector-python
- python-dotenv
- scikit-learn

## Nota importante

TensorFlow, Keras y PyTorch no son necesarios para la versión base del proyecto.
Se pueden agregar después solo si deseas ampliar ChronoCarbon con aprendizaje automático.
