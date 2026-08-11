# PLAN.md — Implementación por etapas

**Objetivo**: automatizar la emisión de certificados de Academia Horizonte con una app web Flask (3 piezas: Bodega `Insumos/` solo lectura, Cocina backend, Salón frontend). Orden acordado: **1) cruce de datos → 2) backend → 3) interfaz**.

**Referencia de datos (ya verificada)**: 24 estudiantes (16 IA × 4 módulos, 8 Excel × 3 módulos), 88 filas de evaluaciones. Clasificación con la política acordada (solo estudiantes del maestro): **19 Aprobación, 3 Participación, 1 Sin certificado** (23 grupos) + 2 inconsistencias: `304560321` sin evaluaciones y `999880777` huérfano.

---

## Etapa 0: Preparar el entorno

**Qué hacer**
- Instalar Python 3.x (hoy **no está instalado** en la máquina) desde python.org (activar "Add to PATH").
- Crear `requirements.txt` con: `flask`, `pandas`, `openpyxl`.
- Crear entorno virtual: `python -m venv .venv` → activarlo → `pip install -r requirements.txt`.

**Cómo validar**
- `python --version` responde sin errores.
- `python -c "import flask, pandas, openpyxl"` se ejecuta sin errores.

---

## Etapa 1: Cruce de datos (validación, primera pieza)

**Qué hacer**
- Crear `validacion.py`: lee ambos Excel y produce un reporte (por consola y `reporte_validacion.txt`), **sin modificar `Insumos/`**:
  - Estudiantes del maestro **sin notas** (hoy: `304560321` Espinoza Leon Javier).
  - IDs en Evaluaciones **sin estudiante en el maestro** (hoy: `999880777`, 4 filas).
  - Duplicados de módulo por grupo y módulos faltantes (hoy: ninguno).
  - Notas/asistencia fuera de rango 0–100 y fechas mal formadas (hoy: ninguno).
  - Encabezados inesperados o columnas faltantes.
- **Decisión tomada (política de cruce)**: solo los estudiantes del maestro generan certificado. `999880777` (huérfano) NO genera certificado aunque cumpla requisitos — se reporta como inconsistencia. `304560321` (sin evaluaciones) no genera certificado y se reporta como inconsistencia.

**Cómo validar**
- `python validacion.py` y comparar el reporte contra lo ya identificado: exactamente las 2 anomalías de cruce y 0 errores de rango/fechas/duplicados.
- Confirmar que los archivos en `Insumos/` quedan intactos.

---

## Etapa 2: Lógica de certificación (núcleo de la Cocina, sin web)

**Qué hacer**
- `lectura.py`: carga los Excel con `pandas`, normaliza `Identificacion` a texto (`str`), quita espacios, valida encabezados. Devuelve datos limpios.
- `logica.py`: agrupa por `Identificacion` + `Programa`; calcula `Promedio` = suma de notas / módulos cursados y `Asistencia` = promedio de `Asistencia_Pct` (comparar con precisión completa, no redondear); clasifica según las reglas de `AGENTS.md` (límites inclusivos `>=`/`<=`).
- `verificar.py`: script que imprime la tabla completa de resultados (estudiante, programa, promedio, asistencia, estado).

**Cómo validar**
- `python verificar.py` debe dar exactamente los conteos del análisis previo con la política aplicada: **19 Aprobación, 3 Participación, 1 Sin certificado** (excluye al huérfano `999880777`).
- Revisar fila por fila contra el análisis ya realizado (estudiantes de Participación: `307650129`, `116890234`, `205430876`; Sin certificado: `111230984`).

---

## Etapa 3: Backend Flask (Cocina servida)

**Qué hacer**
- `app.py`: app Flask que lee los datos **una sola vez al arrancar** y expone rutas:
  - `/` → resumen general (conteos por estado y programa).
  - `/certificados` → tabla de resultados.
  - `/certificado/<identificacion>/<programa>` → detalle/estado de un estudiante.
- Templates mínimos (sin diseño) solo para probar el flujo de datos.

**Cómo validar**
- `python app.py` y abrir `http://127.0.0.1:5000` en el navegador.
- Los conteos mostrados coinciden con la Etapa 2.
- El caso borde `304560321` (sin notas) se muestra sin errores 500, y `999880777` sigue la política acordada.

---

## Etapa 4: Interfaz (Salón)

**Qué hacer**
- `static/`: CSS en **azul marino y dorado** (estilo de `AGENTS.md`).
- `templates/`: página de resumen, tabla de resultados (con filtro por programa/estado) y vista de certificado por estudiante (listo para imprimir).
- El frontend **solo muestra** lo que la Cocina calcula: nada de cálculos ni decisiones en JavaScript.

**Cómo validar**
- Recorrido manual en el navegador: navegación completa sin errores, conteos visibles idénticos a la Etapa 2, vista de impresión del certificado legible (contenido centrado, azul marino/dorado).

---

## Etapa 5 (futuro, fuera de alcance por ahora)

- Generación de PDF real de certificados (p. ej. `weasyprint` o `reportlab`) y soporte de múltiples cohortes (`Cohorte` como parámetro).
