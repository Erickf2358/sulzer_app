# Sulzer Plan vs Real — Aplicación web

Dashboard de avance (plan vs real) para los trabajos internos de la Actualización
Tecnológica SULZER (T2003). Reemplaza/complementa el reporte Power BI usando la
lógica de negocio validada en `sulzer_2.ipynb`.

## Stack

- **Backend**: Django + Django REST Framework + pandas (SQLite para persistencia)
- **Frontend**: React + TypeScript + Tailwind CSS (Vite) + Recharts
- **Idioma**: interfaz 100 % en español

## Cómo ejecutar

Terminal 1 — backend (puerto 8000):

```powershell
cd sulzer_app\backend
.\.venv\Scripts\python.exe manage.py runserver 8000
```

Terminal 2 — frontend (puerto 5173):

```powershell
cd sulzer_app\frontend
npm run dev
```

Abrir **http://localhost:5173**.

## Flujo de uso

1. Pestaña **Cargar datos**: subir `labels.xlsx` (hojas `wbs_label`, `rsc_label`,
   `task_label`) y el avance de Primavera P6 (`avances.txt` / `.xer`).
2. Al procesar, el backend ejecuta el pipeline (parseo XER → merges con etiquetas
   → filtro RT_Labor → distribución diaria por calendario → curvas S niveles 0-3)
   y guarda todo en SQLite. Cada carga queda en el **historial**.
3. Pestaña **Dashboard**: tarjetas KPI, curva S, peso % por zona, resúmenes por
   zona / ruta crítica / desmantelamiento / lining / reparaciones, frentes e hitos.
   El selector de fecha recalcula todos los valores del día.
4. Botón **Descargar** del historial: genera `Resource_Curves.xlsx` con las mismas
   10 hojas que el notebook (compatible con el Power BI existente).

## API

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/health/` | Estado del backend |
| GET/POST | `/api/snapshots/` | Listar cargas / subir archivos (`labels`, `avances`) |
| GET | `/api/snapshots/latest/` | Última carga |
| GET | `/api/snapshots/<id>/debug/` | Filas y totales de verificación |
| GET | `/api/snapshots/<id>/excel/` | Descargar Resource_Curves.xlsx |
| GET | `/api/dashboard/?date=YYYY-MM-DD&snapshot=<id>` | Datos del dashboard |

## Notas de lógica de negocio

- El XER se lee con codificación **cp1252** y decimales con **coma** (`8,0000` = 8.0).
- `WORK_PERIODS` (turnos del calendario "0_SULZER 2T", 18 h/día) está fijo en
  `core/services/pipeline.py`; si el calendario del proyecto cambia hay que
  actualizarlo (mejora futura: derivarlo de la tabla CALENDAR del XER).
- El % real usa denominador FFC (costo real + restante), igual que el notebook.
- La proyección 24 h (`*_fcst`) toma los % del día siguiente (último día queda vacío).
