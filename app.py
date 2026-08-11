# app.py — LA COCINA: servidor web con Flask (Academia Horizonte).
# Ladrillo: IMPORT de librerías (Flask) y de los módulos de la Cocina.
from flask import Flask, render_template, request
import lectura as lc
import logica as lg
from validacion import detectar_inconsistencias

# Ladrillo: VARIABLE + tipo (objeto Flask) — el servidor web en sí.
app = Flask(__name__)

# ------------------------------------------------------------------
# Los datos se leen UNA sola vez al arrancar (PLAN.md). Aquí armamos
# TODO lo que el Salón necesita; la interfaz solo muestra, no calcula.
# ------------------------------------------------------------------
# Ladrillo: VARIABLES (DataFrames) con los Excel ya limpios (lectura.py).
maestro = lc.cargar_maestro()
evaluaciones = lc.cargar_evaluaciones()

# Ladrillo: VARIABLE lista de diccionarios: un resultado por estudiante (logica.py).
resultados = lg.procesar_estudiantes(maestro, evaluaciones)

# Ladrillo: VARIABLE dict con las inconsistencias del cruce (validacion.py).
inconsistencias = detectar_inconsistencias(maestro, evaluaciones)

# Ladrillo: VARIABLE lista con los programas del maestro, para el filtro.
programas = sorted(maestro["Programa"].unique())

# Ladrillo: VARIABLE dict que cuenta certificados por tipo (contador con bucle).
conteos = {"Aprobación": 0, "Participación": 0, "Sin certificado": 0}
for r in resultados:
    # Ladrillo: CONDICIONAL — solo contamos los tipos que ya conocemos.
    if r["certificado"] in conteos:
        conteos[r["certificado"]] += 1


@app.route("/")
def index():
    """Ladrillo: FUNCIÓN + decorador de Flask (@app.route).
    Recibe el filtro por programa (si viene en la URL, p. ej. /?programa=...)"""
    # Ladrillo: VARIABLE str — programa elegido en el filtro (vacío = todos).
    programa_filtro = request.args.get("programa", "").strip()

    # Ladrillo: VARIABLE lista — filas que se mostrarán en la tabla según el filtro.
    filas = []
    # Ladrillo: BUCLE que recorre los resultados y decide si cada uno pasa el filtro.
    for r in resultados:
        # Ladrillo: CONDICIONAL — si hay filtro, solo pasan los de ese programa.
        if programa_filtro and r["programa"] != programa_filtro:
            continue
        # Ladrillo: armamos el DICCIONARIO que el Salón mostrará, con textos ya
        # formateados (redondeo SOLO para mostrar; el cálculo interno no se toca).
        filas.append(
            {
                "identificacion": r["identificacion"],
                "nombre": r["nombre"],
                "programa": r["programa"],
                "modulos": r["modulos_cursados"],
                "promedio_txt": f"{r['promedio']:.2f}",
                "asistencia_txt": f"{r['asistencia']:.2f}",
                "certificado": r["certificado"],
            }
        )

    # Ladrillo: RETURN — entregamos la página ya cocinada al Salón (Jinja2).
    return render_template(
        "index.html",
        filas=filas,
        conteos=conteos,
        programas=programas,
        filtro=programa_filtro,
        inconsistencias=inconsistencias,
        total_estudiantes=len(resultados),
    )


# Ladrillo: CONDICIONAL — el servidor solo arranca si ejecutamos app.py directo.
if __name__ == "__main__":
    # Ladrillo: FUNCIÓN que inicia el servidor en http://localhost:5000
    print("Academia Horizonte lista en http://localhost:5000 (Ctrl+C para detener)")
    app.run(host="127.0.0.1", port=5000, debug=False)
