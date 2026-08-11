# verificar.py — Muestra el resumen de datos y la tabla completa de resultados.
# Ladrillo: IMPORT de los módulos de la Cocina (lectura, lógica y validación).
import lectura as lc
import logica as lg
import validacion as vd

# Ladrillo: VARIABLES con los datos limpios (llamadas a funciones).
maestro = lc.cargar_maestro()
evaluaciones = lc.cargar_evaluaciones()

print("=" * 70)
print("PASO 1 — RESUMEN DE LOS DATOS")
print("=" * 70)

# --- Estudiantes por programa (Bodega: maestro) ---
# Ladrillo: VARIABLE tipo Serie de pandas: conteo por programa.
conteo_por_programa = maestro["Programa"].value_counts()
print("\nEstudiantes en el maestro por programa:")
# Ladrillo: BUCLE sobre los resultados del conteo.
for programa, cantidad in conteo_por_programa.items():
    print(f"  {cantidad:>3}  {programa}")

# --- Cantidad de evaluaciones (Bodega: registro) ---
# Ladrillo: VARIABLE int con la cantidad de filas del DataFrame.
total_evaluaciones = len(evaluaciones)
print(f"\nCantidad de evaluaciones (filas): {total_evaluaciones}")

# --- Módulos existentes ---
# Ladrillo: VARIABLE lista (sin duplicados) de los módulos, ordenada.
modulos = sorted(evaluaciones["Modulo"].unique())
print(f"Módulos existentes: {', '.join(modulos)}")

# --- Rango de notas ---
# Ladrillo: VARIABLES numéricas con el mínimo y el máximo de las notas.
nota_min = evaluaciones["Nota"].min()
nota_max = evaluaciones["Nota"].max()
print(f"Rango de notas: {nota_min} - {nota_max}")

print()
print("=" * 70)
print("PASO 2 — CRUCE POR IDENTIFICACION + PROGRAMA Y CÁLCULO (logica.py)")
print("=" * 70)

# Ladrillo: VARIABLE lista de diccionarios: resultado de la Cocina.
resultados = lg.procesar_estudiantes(maestro, evaluaciones)

# --- Ordenar la tabla por programa y luego por nombre ---
# Ladrillo: función sorted con key (llave) = tupla (programa, nombre).
# Como el nombre va en orden "Apellido Nombre", ordenar por él agrupa por apellido.
resultados = sorted(resultados, key=lambda r: (r["programa"], r["nombre"]))

# --- Encabezado de la tabla ---
print(f"\n{'Identificacion':<14}{'Nombre':<30}{'Programa':<31}{'Mod':>4} {'Prom':>7} {'Asist':>6}  Certificado")
print("-" * 70)

# Ladrillo: BUCLE que imprime una fila por estudiante.
for r in resultados:
    # Ladrillo: redondeo SOLO para mostrar (los cálculos internos usan precisión completa).
    print(
        f"{r['identificacion']:<14}{r['nombre']:<30}{r['programa']:<31}"
        f"{r['modulos_cursados']:>4} {r['promedio']:>7.2f} {r['asistencia']:>6.2f}  {r['certificado']}"
    )

# --- Conteos finales por tipo de certificado ---
print("-" * 70)
# Ladrillo: VARIABLE tipo dict que cuenta los tipos (contador con condicional implícito).
conteos = {}
# Ladrillo: BUCLE que llena el contador.
for r in resultados:
    # Ladrillo: CONDICIONAL — inicializamos el contador del tipo la primera vez.
    if r["certificado"] not in conteos:
        conteos[r["certificado"]] = 0
    # Ladrillo: sumamos uno al tipo encontrado.
    conteos[r["certificado"]] += 1
print("Totales por tipo de certificado:")
for tipo, cantidad in sorted(conteos.items()):
    print(f"  {cantidad:>3}  {tipo}")

# --- Excluidos por política (registros sin estudiante en el maestro) ---
# Ladrillo: VARIABLE con el reporte de inconsistencias (función de validacion.py).
inconsistencias = vd.detectar_inconsistencias(maestro, evaluaciones)
# Ladrillo: CONDICIONAL — solo imprimimos la nota si hay huérfanos excluidos.
if len(inconsistencias["sin_maestro"]) > 0:
    print("\nExcluidos (no generan certificado, ver validacion.py):")
    for huerfano in inconsistencias["sin_maestro"]:
        print(f"  {huerfano['identificacion']}  ({huerfano['filas']} filas en evaluaciones)")
