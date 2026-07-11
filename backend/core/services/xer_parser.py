"""Parser de archivos XER de Primavera P6 (portado de sulzer_2.ipynb).

Un XER es un archivo de texto (cp1252) delimitado por tabs donde cada línea
comienza con un tipo de registro: %T (tabla), %F (columnas), %R (fila).
"""
import io

import pandas as pd

XER_ENCODING = 'cp1252'


def parse_xer(raw_bytes):
    """Parsea el contenido de un XER y devuelve (tables, bad_rows).

    tables: dict nombre_tabla -> DataFrame
    bad_rows: lista de dicts con filas cuyo número de columnas no coincide
    (se conservan igualmente, rellenadas/recortadas como en el notebook).
    """
    tables, bad_rows = {}, []
    current_table, columns, rows = None, None, []

    def save_table():
        if current_table and columns is not None:
            tables[current_table] = pd.DataFrame(rows, columns=columns)

    text = raw_bytes.decode(XER_ENCODING)
    for line_no, line in enumerate(io.StringIO(text), start=1):
        parts = line.rstrip('\r\n').split('\t')
        record_type, *rest = parts

        if record_type == '%T':
            save_table()
            current_table, columns, rows = rest[0], None, []
        elif record_type == '%F':
            columns = rest
        elif record_type == '%R' and columns is not None:
            if len(rest) != len(columns):
                bad_rows.append({
                    'line_no': line_no,
                    'table': current_table,
                    'expected_cols': len(columns),
                    'actual_cols': len(rest),
                })
            rows.append((rest + [None] * len(columns))[:len(columns)])

    save_table()
    return tables, bad_rows
