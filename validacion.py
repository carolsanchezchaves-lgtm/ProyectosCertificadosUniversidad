# validacion.py — Cruce de datos e inconsistencias (Etapa 1 del PLAN.md).
# La FUNCIÓN detectar_inconsistencias la usa la app web (app.py); el bloque
# de abajo imprime el reporte por consola cuando se ejecuta directo.
# Ladrillo: IMPORT de los módulos de la Cocina.
import lectura as lc


def detectar_inconsistencias(maestro, evaluaciones):
    """Ladrillo: FUNCIÓN que devuelve un DICCIONARIO con las anomalías del cruce:
      - 'sin_evaluaciones': lista de estudiantes del maestro sin ninguna fila en evaluaciones
                           (cada ítem: {'identificacion', 'nombre', 'programa'}).
      - 'sin_maestro': lista de identificaciones con evaluaciones que no existen en el
                       maestro (cada ítem: {'identificacion', 'filas'}).
      - 'nota_politica': texto fijo explicando que los huérfanos no generan certificado.
    No modifica los archivos de Insumos/."""
    # Ladrillo: VARIABLE tipo SET (sin duplicados) con las identificaciones de cada archivo.
    ids_maestro = set(maestro["Identificacion"])
    ids_evaluaciones = set(evaluaciones["Identificacion"])

    # --- 1) Estudiantes del maestro SIN ninguna evaluación ---
    # Ladrillo: VARIABLE lista con las cédulas que NO están en las evaluaciones (resta de sets).
    sin_evaluaciones = sorted(ids_maestro - ids_evaluaciones)
    # Ladrillo: VARIABLE lista que arma los diccionarios de detalle (uno por estudiante).
    detalle_sin_evaluaciones = []
    # Ladrillo: BUCLE que recorre cada cédula afectada.
    for id_est in sin_evaluaciones:
        # Ladrillo: VARIABLE con la fila del maestro que coincide con la cédula.
        fila = maestro[maestro["Identificacion"] == id_est].iloc[0]
        # Ladrillo: agregamos un DICCIONARIO con los datos del estudiante.
        detalle_sin_evaluaciones.append(
            {
                "identificacion": id_est,
                "nombre": fila["Nombre_Completo"],
                "programa": fila["Programa"],
            }
        )

    # --- 2) Identificaciones en evaluaciones que NO están en el maestro ---
    # Ladrillo: VARIABLE lista con las cédulas que solo existen en evaluaciones (resta de sets).
    sin_maestro = sorted(ids_evaluaciones - ids_maestro)
    # Ladrillo: VARIABLE lista que arma los diccionarios de detalle (uno por cédula).
    detalle_sin_maestro = []
    # Ladrillo: BUCLE que recorre cada cédula huérfana.
    for id_est in sin_maestro:
        # Ladrillo: VARIABLE int con la cantidad de evaluaciones de esa cédula.
        filas = len(evaluaciones[evaluaciones["Identificacion"] == id_est])
        # Ladrillo: agregamos un DICCIONARIO con la cédula y su cantidad de filas.
        detalle_sin_maestro.append({"identificacion": id_est, "filas": filas})

    # Ladrillo: RETURN — devolvemos un DICCIONARIO con los tres apartados.
    return {
        "sin_evaluaciones": detalle_sin_evaluaciones,
        "sin_maestro": detalle_sin_maestro,
        "nota_politica": (
            "Los registros sin estudiante en el maestro NO generan certificado, "
            "aunque cumplan los requisitos (política de cruce de AGENTS.md)."
        ),
    }


# Bloque de prueba: `python validacion.py` imprime el reporte completo.
# Ladrillo: CONDICIONAL que detecta si el archivo se ejecuta directo o se importa.
if __name__ == "__main__":
    # Ladrillo: VARIABLES con los datos limpios (llamadas a funciones).
    maestro = lc.cargar_maestro()
    evaluaciones = lc.cargar_evaluaciones()
    # Ladrillo: llamamos a la FUNCIÓN principal de este módulo.
    inconsistencias = detectar_inconsistencias(maestro, evaluaciones)

    print("=" * 70)
    print("REPORTE DE INCONSISTENCIAS DEL CRUCE")
    print("=" * 70)

    # --- 1) Estudiantes del maestro SIN ninguna evaluación ---
    print(
        f"\n1) Estudiantes del maestro SIN ninguna evaluación "
        f"({len(inconsistencias['sin_evaluaciones'])}):"
    )
    # Ladrillo: CONDICIONAL — si no hay anomalías lo decimos claro.
    if len(inconsistencias["sin_evaluaciones"]) == 0:
        print("   (ninguno)")
    else:
        # Ladrillo: BUCLE que muestra cada estudiante afectado.
        for estudiante in inconsistencias["sin_evaluaciones"]:
            print(
                f"   {estudiante['identificacion']}  {estudiante['nombre']}  "
                f"[{estudiante['programa']}]"
            )

    # --- 2) Identificaciones en evaluaciones que NO están en el maestro ---
    print(
        f"\n2) Identificaciones en evaluaciones que NO están en el maestro "
        f"({len(inconsistencias['sin_maestro'])}):"
    )
    # Ladrillo: CONDICIONAL — si no hay anomalías lo decimos claro.
    if len(inconsistencias["sin_maestro"]) == 0:
        print("   (ninguna)")
    else:
        # Ladrillo: BUCLE que muestra cada cédula huérfana.
        for huerfano in inconsistencias["sin_maestro"]:
            print(
                f"   {huerfano['identificacion']}  ({huerfano['filas']} filas en evaluaciones)"
            )

    # --- 3) Nota de política ---
    # Ladrillo: FUNCIÓN print para ver el texto de la política en pantalla.
    print(f"\n3) {inconsistencias['nota_politica']}")

    print("\nResumen: los archivos en Insumos/ NO fueron modificados.")
