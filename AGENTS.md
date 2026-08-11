# AGENTS.md

## Comunicación

- Responder siempre al usuario en **español**, sin importar el idioma del prompt. Mantener términos técnicos en inglés solo cuando sean nombres de archivos, columnas o código.
- Explicar en **español sencillo** lo que se esté haciendo, a medida que se trabaja.

## Contexto del proyecto

Somos **Academia Horizonte**, un centro de formación que imparte programas técnicos a empresas. Al cerrar cada cohorte emitimos certificados por estudiante. Hoy el proceso es manual en Excel y Word; vamos a automatizarlo como una **aplicación web**.

## Arquitectura (3 piezas)

- **Bodega** (datos): los Excel en `Insumos/`. **NO se modifican.**
- **Cocina** (backend): Python con Flask, en `app.py`. Toda la lógica va aquí, **nunca en la interfaz**.
- **Salón** (frontend): páginas web HTML servidas por Flask. Solo muestra información; no calcula ni decide.

## Stack y estructura técnica

- **Librerías**: Flask (servidor + templates Jinja2) y `pandas` + `openpyxl` (lectura de los Excel). Definidas en `requirements.txt`.
- **Estructura prevista**: `app.py` (rutas), `lectura.py` (carga y limpieza de los Excel), `logica.py` (reglas de negocio), `validacion.py` (cruce de datos), `templates/` (HTML), `static/` (CSS), `requirements.txt`.
- Los Excel se leen **una sola vez al arrancar**; `Insumos/` es solo lectura, la app nunca escribe ahí.
- `Identificacion` se normaliza siempre a texto (`str`) al unir (evitar choque int vs str).
- Comparar promedios con precisión completa; redondear solo para mostrar.
- La implementación por etapas y su validación están en **`PLAN.md`**.

## Repo state

- Stack decidido (web app Flask + pandas), pero **aún no hay código, ni build tooling, ni git repo**. Solo existen `AGENTS.md`, `PLAN.md` y los datos en `Insumos/`.
- No crear archivos fuera de la estructura acordada (ver `PLAN.md`); proponer cualquier cambio de estructura antes de implementarlo.

## Archivos de entrada

Ambos `.xlsx` con fila de encabezados congelada; sin fórmulas, sin hojas extra. Los conteos de filas incluyen encabezado + datos.

### `Insumos/Maestro_Estudiantes.xlsx` (25 filas = 24 estudiantes)
Columns: `Identificacion` | `Nombre_Completo` | `Correo` | `Programa` | `Cohorte`
Lista oficial de estudiantes.

### `Insumos/Registro_Evaluaciones.xlsx` (89 filas = 88 registros)
Columns: `Identificacion` | `Programa` | `Modulo` | `Nota` | `Asistencia_Pct` | `Fecha_Cierre`
Notas (0–100) y asistencia por módulo.

## Reglas de negocio

- **Promedio** = suma de `Nota` / cantidad de módulos cursados.
- **Asistencia** = promedio de `Asistencia_Pct`.
- Se agrupa por `Identificacion` + `Programa`. Un certificado por estudiante y programa.
- **Aprobación**: `Promedio >= 70` y `Asistencia >= 80`.
- **Participación**: `Promedio < 70` y `Asistencia >= 80`.
- **Sin certificado**: `Asistencia < 80`.
- Los límites **incluyen** el valor (`>=`/`<=`, no `>`/`<`).
- **Política de cruce** (acordada): solo los estudiantes **del maestro** generan certificado. Los registros huérfanos (ID en evaluaciones sin estudiante en el maestro, p. ej. `999880777`) **no** generan certificado y se reportan como inconsistencia. Los estudiantes del maestro sin evaluaciones (p. ej. `304560321`) se reportan como inconsistencia y no generan certificado.

## Estilo de trabajo

- Código simple y comentado en español, señalando los "ladrillos": variables, tipos, condicionales, bucles y funciones.
- Diseño web en **azul marino y dorado**.

## Convenciones de datos

- `Identificacion` es la llave de unión entre ambos archivos (texto, p. ej. `101230456`). `Fecha_Cierre` es una fecha ISO simple (`YYYY-MM-DD`), no un serial de Excel.
- `Nombre_Completo` está en orden **"Apellido(s) Nombre"** (p. ej. `Rojas Mendez Camila`).
- `Programa`: `Técnico en IA Aplicada`, `Excel Avanzado para Negocios`. `Modulo`: `Módulo 1`–`Módulo 4`. `Cohorte`: `2026-A`.
- Encabezados y valores están en español — mantener consistencia (los acentos importan: `Módulo`, no `Modulo`).
- Ambos Excel contienen **datos de ejemplo/placeholder** (correos `@ejemplo.cr`, nombres sintéticos). No tratarlos como registros reales.