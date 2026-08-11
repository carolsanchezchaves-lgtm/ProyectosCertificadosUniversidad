# lectura.py — Carga y limpieza de los Excel (Bodega -> Cocina)
# Ladrillo: IMPORT de librerías (pandas para leer Excel, pathlib para rutas).
import pandas as pd
from pathlib import Path

# RUTA_BASE apunta a la raíz del proyecto (carpeta del archivo actual).
# Ladrillo: VARIABLE de tipo Path, nos permite armar rutas sin importar dónde corra el script.
RUTA_BASE = Path(__file__).resolve().parent
RUTA_INSUMOS = RUTA_BASE / "Insumos"

# Columnas esperadas en cada archivo (para validar que no cambien los encabezados).
# Ladrillo: VARIABLE tipo TUPLA (lista fija) con nombres de columnas.
COLUMNAS_MAESTRO = ("Identificacion", "Nombre_Completo", "Correo", "Programa", "Cohorte")
COLUMNAS_EVALUACIONES = ("Identificacion", "Programa", "Modulo", "Nota", "Asistencia_Pct", "Fecha_Cierre")


def _normalizar_identificacion(df):
    """Ladrillo: FUNCIÓN auxiliar (privada, empieza con _).
    Convierte Identificacion a TEXTO (str) y le quita espacios: evita que
    un número (int) no coincida con el mismo valor como texto (str) al cruzar."""
    # Ladrillo: VARIABLE + tipo (pandas.Series de texto).
    df["Identificacion"] = df["Identificacion"].astype(str).str.strip()
    # Ladrillo: RETURN devuelve el DataFrame ya corregido.
    return df


def _validar_columnas(df, esperadas, nombre_archivo):
    """Ladrillo: FUNCIÓN. Comprueba que el Excel tenga los encabezados esperados.
    Devuelve True si están todas las columnas y False si falta alguna."""
    # Ladrillo: CONDICIONAL — si falta alguna columna, el programa debe avisarnos.
    faltantes = [col for col in esperadas if col not in df.columns]
    if faltantes:
        # Ladrillo: BUCLE for que imprime cada columna faltante.
        for col in faltantes:
            print(f"  [AVISO] Falta la columna '{col}' en {nombre_archivo}")
        # Ladrillo: RETURN False avisa al llamador que no podemos continuar.
        return False
    # Ladrillo: RETURN True = todas las columnas presentes.
    return True


def cargar_maestro(nombre="Maestro_Estudiantes.xlsx"):
    """Ladrillo: FUNCIÓN principal. Lee el maestro de estudiantes y lo limpia."""
    ruta = RUTA_INSUMOS / nombre
    # Ladrillo: VARIABLE + tipo (DataFrame de pandas).
    df = pd.read_excel(ruta)
    if not _validar_columnas(df, COLUMNAS_MAESTRO, nombre):
        # Ladrillo: CONDICIONAL — con columnas faltantes no hay con qué trabajar.
        raise ValueError(f"Encabezados inválidos en {nombre}: {list(df.columns)}")
    # Ladrillo: FUNCIÓN llamada desde otra función (composición de ladrillos).
    df = _normalizar_identificacion(df)
    # Limpiamos espacios en el resto de columnas de texto.
    for col in ["Nombre_Completo", "Programa", "Cohorte", "Correo"]:
        df[col] = df[col].astype(str).str.strip()
    return df


def cargar_evaluaciones(nombre="Registro_Evaluaciones.xlsx"):
    """Ladrillo: FUNCIÓN principal. Lee las evaluaciones y las limpia."""
    ruta = RUTA_INSUMOS / nombre
    df = pd.read_excel(ruta)
    if not _validar_columnas(df, COLUMNAS_EVALUACIONES, nombre):
        # Ladrillo: CONDICIONAL — igual que en el maestro, exigimos los encabezados.
        raise ValueError(f"Encabezados inválidos en {nombre}: {list(df.columns)}")
    df = _normalizar_identificacion(df)
    # Nota y Asistencia_Pct deben ser números (0-100) para poder promediarlos.
    # Ladrillo: VARIABLE + tipo (numérico flotante).
    df["Nota"] = pd.to_numeric(df["Nota"], errors="coerce")
    df["Asistencia_Pct"] = pd.to_numeric(df["Asistencia_Pct"], errors="coerce")
    # Quitamos filas donde la nota no se pudo leer (NaN) para no romper los promedios.
    # Ladrillo: CONDICIONAL (filtrado) + asignación de nuevo valor a la VARIABLE df.
    df = df.dropna(subset=["Nota", "Asistencia_Pct"])
    return df


# Este bloque permite probar el módulo directo: `python lectura.py`
# Ladrillo: CONDICIONAL que detecta si el archivo se ejecuta directo o se importa.
if __name__ == "__main__":
    # Ladrillo: VARIABLES que guardan el resultado de cada función.
    maestro = cargar_maestro()
    evaluaciones = cargar_evaluaciones()
    # Ladrillo: FUNCIÓN print para ver el resumen en pantalla.
    print(f"Maestro: {len(maestro)} estudiantes | Evaluaciones: {len(evaluaciones)} filas")
