"""Arma la respuesta del dashboard a partir de los frames de un snapshot.

Mapeo de las tarjetas del Power BI (todas desde Curve_Level_0 en la fecha):
- Cost Plan     = target_cost_value / target_cost_cumulative
- Cost Actual   = act_reg_cost_value / act_reg_cost_cumulative
- % Plan        = target_cost_daily_pct / target_cost_plan_pct
- % Actual      = act_reg_cost_daily_pct / act_reg_cost_plan_pct (denominador FFC)
- % Look ahead  = target_cost_daily_pct_fcst / target_cost_plan_pct_fcst
"""
import math

import pandas as pd

CATEGORIAS_LABEL2 = ['Desmantelamiento', 'Lining', 'Reparaciones']


def _f(value):
    """float JSON-safe (NaN -> None)."""
    if value is None:
        return None
    value = float(value)
    return None if math.isnan(value) else value


def _pct_rows(df_at_date, name_col):
    """Filas de tabla resumen con el patrón de columnas pct del PBI."""
    rows = []
    for _, r in df_at_date.iterrows():
        plan_cum = _f(r['target_cost_plan_pct']) or 0.0
        act_cum = _f(r['act_reg_cost_plan_pct']) or 0.0
        rows.append({
            'nombre': r[name_col],
            'plan_dia': _f(r['target_cost_daily_pct']),
            'plan_acum': plan_cum,
            'real_acum': act_cum,
            'dif_acum': round(act_cum - plan_cum, 4),
            'fcst_dia': _f(r['target_cost_daily_pct_fcst']),
            'fcst_acum': _f(r['target_cost_plan_pct_fcst']),
        })
    return rows


def build_dashboard(snapshot, fecha=None):
    curve0 = snapshot.load_frame('Curve_Level_0')
    curve1 = snapshot.load_frame('Curve_Level_1')
    curve2 = snapshot.load_frame('Curve_Level_2')
    curve3 = snapshot.load_frame('Curve_Level_3')
    df_frente = snapshot.load_frame('FRENTE')
    df_task = snapshot.load_frame('TASK')

    for c in (curve0, curve1, curve2, curve3):
        c['date'] = pd.to_datetime(c['date'])

    fechas = sorted(curve0['date'].dt.strftime('%Y-%m-%d').unique().tolist())
    if fecha is None or fecha not in fechas:
        fecha = fechas[0]
    fecha_dt = pd.Timestamp(fecha)

    # --- KPIs (nivel 0, fila de la fecha) ---
    fila = curve0[curve0['date'] == fecha_dt].iloc[0]
    kpis = {
        'cost_plan': {'dia': _f(fila['target_cost_value']),
                      'acumulado': _f(fila['target_cost_cumulative'])},
        'cost_actual': {'dia': _f(fila['act_reg_cost_value']),
                        'acumulado': _f(fila['act_reg_cost_cumulative'])},
        'pct_plan': {'dia': _f(fila['target_cost_daily_pct']),
                     'acumulado': _f(fila['target_cost_plan_pct'])},
        'pct_actual': {'dia': _f(fila['act_reg_cost_daily_pct']),
                       'acumulado': _f(fila['act_reg_cost_plan_pct'])},
        'pct_lookahead': {'dia': _f(fila['target_cost_daily_pct_fcst']),
                          'acumulado': _f(fila['target_cost_plan_pct_fcst'])},
    }

    # --- Serie del gráfico principal (todas las fechas, nivel 0) ---
    curva = [
        {
            'fecha': d.strftime('%Y-%m-%d'),
            'plan_dia': _f(r['target_cost_value']),
            'real_dia': _f(r['act_reg_cost_value']),
            'plan_acum': _f(r['target_cost_cumulative']),
        }
        for d, r in curve0.set_index('date').iterrows()
    ]

    # --- Peso % por zona (participación de target_qty, solo zonas Z.*) ---
    zonas_mask = curve1['WBS PARENT NAME'].str.startswith('Z.')
    totales_zona = (
        curve1[zonas_mask]
        .groupby('WBS PARENT NAME')['cumulative'].max()
        .sort_index()
    )
    gran_total = totales_zona.sum()
    peso = [
        {'zona': zona, 'pct': round(total / gran_total, 4) if gran_total else 0}
        for zona, total in totales_zona.items()
    ]

    # --- Resumen por zonas (nivel 1 en la fecha) ---
    zonas_at = curve1[zonas_mask & (curve1['date'] == fecha_dt)].sort_values('WBS PARENT NAME')
    zonas = _pct_rows(zonas_at, 'WBS PARENT NAME')

    # --- Resumen por ruta crítica (nivel 3 en la fecha) ---
    rc_at = curve3[curve3['date'] == fecha_dt].sort_values('wbs_name')
    ruta_critica = _pct_rows(rc_at, 'wbs_name')

    # --- Resúmenes por categoría (nivel 2 en la fecha, por WBS label2) ---
    categorias = {}
    c2_at = curve2[curve2['date'] == fecha_dt]
    for etiqueta in CATEGORIAS_LABEL2:
        sub = c2_at[c2_at['WBS label2'] == etiqueta].sort_values('wbs_name')
        categorias[etiqueta.lower()] = _pct_rows(sub, 'wbs_name')

    # --- Resumen por Frente ---
    frente = [
        {
            'frente': r['Frente'],
            'target_qty': _f(r['target_qty']),
            'act_reg_cost': _f(r['act_reg_cost']),
            'target_cost': _f(r['target_cost']),
            'remain_cost': _f(r['remain_cost']),
        }
        for _, r in df_frente.iterrows()
    ]

    # --- Hitos de entrega (milestones de fin) ---
    df_hitos = df_task[df_task['task_type'] == 'TT_FinMile'].copy()
    df_hitos['target_end_date'] = pd.to_datetime(df_hitos['target_end_date'], errors='coerce')
    df_hitos['target_start_date'] = pd.to_datetime(df_hitos['target_start_date'], errors='coerce')
    df_hitos = df_hitos.sort_values('target_end_date')
    hitos = [
        {
            'nombre': r['task_name'],
            'fecha_inicio': r['target_start_date'].strftime('%Y-%m-%d')
            if pd.notna(r['target_start_date']) else None,
            'fecha_fin': r['target_end_date'].strftime('%Y-%m-%d')
            if pd.notna(r['target_end_date']) else None,
        }
        for _, r in df_hitos.iterrows()
    ]

    return {
        'snapshot': {
            'id': snapshot.pk,
            'creado': snapshot.created_at.isoformat(),
            'proyecto': snapshot.project_name,
            'fecha_exportacion': snapshot.export_date,
        },
        'fechas': fechas,
        'fecha': fecha,
        'kpis': kpis,
        'curva': curva,
        'peso': peso,
        'zonas': zonas,
        'ruta_critica': ruta_critica,
        'categorias': categorias,
        'frente': frente,
        'hitos': hitos,
    }
