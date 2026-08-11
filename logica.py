# logica.py — Reglas de negocio de Academia Horizonte (Cocina).
# No sabe nada de archivos ni de web: solo recibe datos y devuelve resultados.


def calcular_promedio(valores):
    """Ladrillo: FUNCIÓN #1 (la pide el plan).
    Promedio = suma de los valores / cantidad de valores (módulos cursados).
    Recibe una lista de números y devuelve un float con precisión completa."""
    # Ladrillo: VARIABLE (acumulador) de tipo numérico; empieza en cero.
    suma = 0.0
    # Ladrillo: BUCLE (for) — recorre la lista y va sumando cada valor.
    for v in valores:
        # Ladrillo: operación de acumulación dentro del bucle.
        suma += v
    # Ladrillo: CONDICIONAL — evita dividir entre cero si el estudiante no tiene módulos.
    if len(valores) == 0:
        return 0.0
    # Ladrillo: RETURN — devuelve el promedio sin redondear (se redondea solo al mostrar).
    return suma / len(valores)


def decidir_certificado(promedio, asistencia):
    """Ladrillo: FUNCIÓN #2 (la pide el plan).
    Clasifica a un estudiante según AGENTS.md:
      - Aprobación      : Promedio >= 70 y Asistencia >= 80
      - Participación   : Promedio < 70 y Asistencia >= 80
      - Sin certificado : Asistencia < 80
    Devuelve un str con el tipo de certificado."""
    # Ladrillo: CONDICIONALES (if / elif / else) con los límites INCLUSIVOS (>= y <=).
    if promedio >= 70 and asistencia >= 80:
        # Ladrillo: RETURN que corta la función y devuelve el tipo.
        return "Aprobación"
    elif promedio < 70 and asistencia >= 80:
        return "Participación"
    else:
        # Ladrillo: else — caso restante: asistencia < 80, sin importar el promedio.
        return "Sin certificado"


def procesar_estudiantes(maestro, evaluaciones):
    """Ladrillo: FUNCIÓN que arma todo el flujo de la Cocina.
    Cruza ambos archivos por Identificacion + Programa y calcula, por estudiante:
    módulos cursados, promedio, asistencia promedio y tipo de certificado.
    POLÍTICA (AGENTS.md): solo los estudiantes del maestro generan certificado;
    los registros huérfanos se omiten aquí y se reportan aparte (validacion.py).
    Recibe los DataFrames ya limpios (de lectura.py) y devuelve una LISTA de
    diccionarios, lista, con uno por grupo (estudiante + programa)."""
    # Ladrillo: VARIABLE tipo DICCIONARIO: clave = (id, programa), valor = acumulador.
    grupos = {}
    # Ladrillo: BUCLE (for) sobre cada fila de evaluaciones (cada fila es un módulo cursado).
    for _, fila in evaluaciones.iterrows():
        # Ladrillo: VARIABLE tipo TUPLA — la llave de unión: id + programa (AGENTS.md).
        clave = (fila["Identificacion"], fila["Programa"])
        # Ladrillo: CONDICIONAL — si la llave es nueva, creamos su casillero en el dict.
        if clave not in grupos:
            # Ladrillo: VARIABLES anidadas dentro del dict: listas para notas y asistencias,
            # y un set para contar módulos DISTINTOS sin repetir.
            grupos[clave] = {"notas": [], "asistencias": [], "modulos": set()}
        # Ladrillo: dentro del dict guardamos cada valor de la fila actual.
        grupos[clave]["notas"].append(fila["Nota"])
        grupos[clave]["asistencias"].append(fila["Asistencia_Pct"])
        grupos[clave]["modulos"].add(fila["Modulo"])

    # Ladrillo: VARIABLE tipo LISTA — aquí se acumulan los resultados por estudiante.
    resultados = []
    # Ladrillo: BUCLE sobre cada grupo calculado (clave y sus acumuladores).
    for clave, acumulador in grupos.items():
        # Ladrillo: VARIABLES + tipo (str la identificación, int los módulos).
        identificacion, programa = clave
        modulos_cursados = len(acumulador["modulos"])  # ladrillo: función len
        # Ladrillo: llamamos a las FUNCIONES calcular_promedio (ladrillo reutilizable).
        promedio = calcular_promedio(acumulador["notas"])
        asistencia = calcular_promedio(acumulador["asistencias"])
        # Ladrillo: llamamos a la FUNCIÓN decidir_certificado con condicionales internos.
        certificado = decidir_certificado(promedio, asistencia)

        # Ladrillo: buscamos el nombre en el maestro (cruce) para la tabla.
        # Ladrillo: VARIABLE tipo FILTRO (pandas) — filas del maestro que coinciden.
        coincidencias = maestro[
            (maestro["Identificacion"] == identificacion) & (maestro["Programa"] == programa)
        ]
        # Ladrillo: CONDICIONAL — si el estudiante está en el maestro tomamos su nombre.
        # POLÍTICA: si NO está (registro huérfano), no genera certificado y lo omitimos.
        if len(coincidencias) > 0:
            # Ladrillo: VARIABLE str con el nombre completo del estudiante.
            nombre = coincidencias.iloc[0]["Nombre_Completo"]
        else:
            # Ladrillo: continue corta el bucle para este grupo y pasa al siguiente.
            continue

        # Ladrillo: armamos el DICCIONARIO de resultado de este estudiante (un "ladrillo" de datos).
        resultados.append(
            {
                "identificacion": identificacion,
                "nombre": nombre,
                "programa": programa,
                "modulos_cursados": modulos_cursados,
                "promedio": promedio,      # float con precisión completa (no redondeado)
                "asistencia": asistencia,  # float con precisión completa (no redondeado)
                "certificado": certificado,  # str con el tipo según AGENTS.md
            }
        )
    return resultados


# Bloque para probar el módulo directo: `python logica.py`
if __name__ == "__main__":
    # Ladrillo: IMPORT dentro del bloque de prueba (no ensucia el resto del archivo).
    import lectura as lc

    # Ladrillo: VARIABLES + llamadas a las funciones de los otros ladrillos.
    maestro = lc.cargar_maestro()
    evaluaciones = lc.cargar_evaluaciones()
    resumen = procesar_estudiantes(maestro, evaluaciones)
    print(f"Grupos procesados: {len(resumen)}")
