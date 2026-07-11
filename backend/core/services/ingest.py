"""Creación de snapshots a partir de labels.xlsx + avances.txt (XER)."""
import io

from django.core.files.base import ContentFile

from ..models import Snapshot
from . import labels as labels_svc
from . import pipeline
from . import xer_parser

# Tablas del XER que usa la lógica de negocio (sulzer_2.ipynb)
XER_TABLES = ['PROJWBS', 'TASK', 'TASKRSRC', 'RSRC', 'ACTVCODE']


def create_snapshot(labels_upload, xer_upload):
    """Parsea ambos archivos, crea el Snapshot y persiste los DataFrames base.

    Devuelve (snapshot, error). Si error no es None, no se creó nada.
    """
    labels_bytes = labels_upload.read()
    xer_bytes = xer_upload.read()

    try:
        tables, bad_rows = xer_parser.parse_xer(xer_bytes)
    except Exception as exc:  # archivo no es un XER válido
        return None, f'No se pudo leer el archivo XER: {exc}'

    missing = [t for t in XER_TABLES if t not in tables]
    if missing:
        return None, f'El XER no contiene las tablas requeridas: {", ".join(missing)}'

    try:
        label_frames = labels_svc.load_labels(io.BytesIO(labels_bytes))
    except Exception as exc:
        return None, f'No se pudo leer labels.xlsx: {exc}'

    # Encabezado ERMHDR: ERMHDR <versión> <fecha-export> ...
    first_line = xer_bytes.decode(xer_parser.XER_ENCODING).splitlines()[0].split('\t')
    export_date = first_line[2] if first_line[0] == 'ERMHDR' and len(first_line) > 2 else ''

    project_name = ''
    if 'PROJECT' in tables and 'proj_short_name' in tables['PROJECT'].columns:
        project_name = str(tables['PROJECT']['proj_short_name'].iloc[0])

    try:
        result_frames = pipeline.run_pipeline(tables, label_frames)
    except Exception as exc:
        return None, f'Error al ejecutar la lógica de negocio: {exc}'

    df_frente = result_frames['FRENTE']
    stats = {
        'tablas': [
            {'nombre': name, 'filas': int(df.shape[0]), 'columnas': int(df.shape[1])}
            for name, df in tables.items()
        ],
        'filas_invalidas': len(bad_rows),
        'labels': {name: int(len(df)) for name, df in label_frames.items()},
        'fecha_exportacion': export_date,
        'resultados': {name: int(len(df)) for name, df in result_frames.items()},
        'totales': {
            'target_qty': float(df_frente['target_qty'].sum()),
            'target_cost': float(df_frente['target_cost'].sum()),
            'act_reg_cost': float(df_frente['act_reg_cost'].sum()),
            'remain_cost': float(df_frente['remain_cost'].sum()),
        },
    }

    snapshot = Snapshot.objects.create(
        labels_name=labels_upload.name,
        xer_name=xer_upload.name,
        export_date=export_date,
        project_name=project_name,
        stats=stats,
    )
    snapshot.labels_file.save(labels_upload.name, ContentFile(labels_bytes), save=False)
    snapshot.xer_file.save(xer_upload.name, ContentFile(xer_bytes), save=True)

    for name, df in label_frames.items():
        snapshot.save_frame(name, df)
    for name, df in result_frames.items():
        snapshot.save_frame(name, df)

    return snapshot, None
