# app.py — LA COCINA: servidor web con Flask (Academia Horizonte).
# Ladrillo: IMPORT de librerías (Flask) y de los módulos de la Cocina.
import json
import os
from functools import wraps
from urllib.parse import quote
from urllib.request import Request, urlopen

from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash, generate_password_hash
import lectura as lc
import logica as lg
from validacion import detectar_inconsistencias

# Ladrillo: VARIABLE + tipo (objeto Flask) — el servidor web en sí.
app = Flask(__name__)
# Ladrillo: VARIABLE str — llave de sesión (debe venir de variable de entorno en producción).
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "solo-desarrollo-cambiar")


def cargar_usuarios_desde_entorno():
    """Ladrillo: FUNCIÓN que arma un diccionario de usuarios desde variables de entorno.
    Espera una variable USUARIOS_APP_JSON con formato:
    [
      {"correo": "admin@empresa.com", "rol": "admin", "password_hash": "..."},
      {"correo": "usuario@empresa.com", "rol": "normal", "password_hash": "..."}
    ]
    """
    usuarios_cargados = {}
    usuarios_json = os.environ.get("USUARIOS_APP_JSON", "").strip()
    if not usuarios_json:
        return usuarios_cargados

    try:
        lista_usuarios = json.loads(usuarios_json)
    except json.JSONDecodeError:
        print("ADVERTENCIA: USUARIOS_APP_JSON no tiene formato JSON válido.")
        return usuarios_cargados

    # Ladrillo: BUCLE para guardar los usuarios válidos por correo (minúscula).
    for item in lista_usuarios:
        correo = str(item.get("correo", "")).strip().lower()
        rol = str(item.get("rol", "normal")).strip().lower()
        password_hash = str(item.get("password_hash", "")).strip()
        if not correo or not password_hash:
            continue
        if rol not in {"admin", "normal"}:
            rol = "normal"
        usuarios_cargados[correo] = {"rol": rol, "password_hash": password_hash}

    return usuarios_cargados


def usuarios_kv_activo():
    """Ladrillo: FUNCIÓN booleana — activa almacenamiento persistente en Vercel KV."""
    return bool(os.environ.get("KV_REST_API_URL", "").strip() and os.environ.get("KV_REST_API_TOKEN", "").strip())


def ejecutar_comando_kv(*argumentos):
    """Ladrillo: FUNCIÓN para llamar comandos REST de Vercel KV/Upstash."""
    url_base = os.environ.get("KV_REST_API_URL", "").strip().rstrip("/")
    token = os.environ.get("KV_REST_API_TOKEN", "").strip()
    if not url_base or not token:
        return None

    ruta = "/".join(quote(str(arg), safe="") for arg in argumentos)
    url = f"{url_base}/{ruta}"
    req = Request(url, headers={"Authorization": f"Bearer {token}"})

    try:
        with urlopen(req, timeout=8) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            return payload.get("result")
    except Exception as e:
        print(f"ADVERTENCIA: fallo al consultar KV ({e}).")
        return None


def clave_usuario(correo):
    """Ladrillo: FUNCIÓN str para estandarizar la llave en almacenamiento."""
    return f"usuario:{correo}"


def obtener_usuario(correo):
    """Ladrillo: FUNCIÓN que busca un usuario por correo."""
    correo_normalizado = str(correo).strip().lower()
    if not correo_normalizado:
        return None

    if usuarios_kv_activo():
        valor = ejecutar_comando_kv("get", clave_usuario(correo_normalizado))
        if not valor:
            return None
        try:
            return json.loads(valor)
        except (json.JSONDecodeError, TypeError):
            return None

    return usuarios_memoria.get(correo_normalizado)


def guardar_usuario(correo, rol, password_hash):
    """Ladrillo: FUNCIÓN que crea/actualiza un usuario en almacenamiento."""
    correo_normalizado = str(correo).strip().lower()
    rol_normalizado = str(rol).strip().lower()
    if rol_normalizado not in {"admin", "normal"}:
        rol_normalizado = "normal"

    usuario = {"rol": rol_normalizado, "password_hash": str(password_hash).strip()}
    if usuarios_kv_activo():
        valor = json.dumps(usuario)
        resultado = ejecutar_comando_kv("set", clave_usuario(correo_normalizado), valor)
        return resultado == "OK"

    usuarios_memoria[correo_normalizado] = usuario
    return True


def asegurar_admin_inicial():
    """Ladrillo: FUNCIÓN para garantizar al menos un admin de arranque."""
    correo_admin = os.environ.get("ADMIN_INICIAL_CORREO", "").strip().lower()
    hash_admin = os.environ.get("ADMIN_INICIAL_PASSWORD_HASH", "").strip()
    if not correo_admin or not hash_admin:
        return
    if obtener_usuario(correo_admin):
        return
    guardar_usuario(correo_admin, "admin", hash_admin)


def login_requerido(funcion):
    """Ladrillo: FUNCIÓN decoradora que bloquea rutas para usuarios sin sesión."""

    @wraps(funcion)
    def envoltura(*args, **kwargs):
        if "correo" not in session:
            return redirect(url_for("login"))
        return funcion(*args, **kwargs)

    return envoltura


def admin_requerido(funcion):
    """Ladrillo: FUNCIÓN decoradora que bloquea rutas para no administradores."""

    @wraps(funcion)
    def envoltura(*args, **kwargs):
        if session.get("rol", "normal") != "admin":
            flash("Solo un administrador puede realizar esta acción.", "error")
            return redirect(url_for("index"))
        return funcion(*args, **kwargs)

    return envoltura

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


# Ladrillo: VARIABLE dict con usuarios permitidos (correo -> rol + hash de contraseña).
usuarios_memoria = cargar_usuarios_desde_entorno()
asegurar_admin_inicial()


@app.route("/login", methods=["GET", "POST"])
def login():
    """Ladrillo: FUNCIÓN de acceso con correo + contraseña."""
    if "correo" in session:
        return redirect(url_for("index"))

    if request.method == "POST":
        correo = request.form.get("correo", "").strip().lower()
        contrasena = request.form.get("contrasena", "")
        usuario = obtener_usuario(correo)

        # Ladrillo: CONDICIONAL — validamos usuario y contraseña contra hash seguro.
        if usuario and check_password_hash(usuario["password_hash"], contrasena):
            session["correo"] = correo
            session["rol"] = usuario["rol"]
            return redirect(url_for("index"))

        flash("Credenciales inválidas. Intenta de nuevo.", "error")

    sin_usuarios = (not usuarios_kv_activo()) and (not bool(usuarios_memoria))
    return render_template("login.html", sin_usuarios=sin_usuarios)


@app.route("/logout", methods=["POST"])
@login_requerido
def logout():
    """Ladrillo: FUNCIÓN para cerrar sesión."""
    session.clear()
    return redirect(url_for("login"))


@app.route("/admin/usuarios", methods=["POST"])
@login_requerido
@admin_requerido
def crear_usuario_normal():
    """Ladrillo: FUNCIÓN para que admin cree usuarios normales con contraseña."""
    correo_nuevo = request.form.get("correo_nuevo", "").strip().lower()
    contrasena_nueva = request.form.get("contrasena_nueva", "")

    if not correo_nuevo or not contrasena_nueva:
        flash("Debes completar correo y contraseña.", "error")
        return redirect(url_for("index"))

    if len(contrasena_nueva) < 8:
        flash("La contraseña debe tener al menos 8 caracteres.", "error")
        return redirect(url_for("index"))

    if obtener_usuario(correo_nuevo):
        flash("Ese correo ya tiene acceso registrado.", "error")
        return redirect(url_for("index"))

    hash_nuevo = generate_password_hash(contrasena_nueva)
    guardado_ok = guardar_usuario(correo_nuevo, "normal", hash_nuevo)
    if not guardado_ok:
        flash("No se pudo guardar el usuario en el almacenamiento configurado.", "error")
        return redirect(url_for("index"))

    flash(f"Acceso creado para {correo_nuevo}.", "ok")
    return redirect(url_for("index"))


@app.route("/")
@login_requerido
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
        usuario_correo=session.get("correo", ""),
        usuario_rol=session.get("rol", "normal"),
    )


# Ladrillo: CONDICIONAL — el servidor solo arranca si ejecutamos app.py directo.
if __name__ == "__main__":
    # Ladrillo: FUNCIÓN que inicia el servidor en http://localhost:5000
    print("Academia Horizonte lista en http://localhost:5000 (Ctrl+C para detener)")
    app.run(host="127.0.0.1", port=5000, debug=False)
