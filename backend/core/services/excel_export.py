"""Genera Resource_Curves.xlsx con las mismas 10 hojas que el notebook,
para seguir alimentando el reporte Power BI."""
import io

import pandas as pd

SHEETS = [
    'RSC', 'WBS', 'ACODE', 'TSKRSC', 'TSKRSC_DAILY', 'TASK',
    'Curve_Level_0', 'Curve_Level_1', 'Curve_Level_2', 'Curve_Level_3',
]


def build_excel(snapshot):
    """Devuelve un BytesIO con el archivo Excel del snapshot."""
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        for name in SHEETS:
            df = snapshot.load_frame(name)
            df.to_excel(writer, sheet_name=name, index=False)
    buffer.seek(0)
    return buffer
