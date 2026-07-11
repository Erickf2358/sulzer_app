"""Lógica de negocio portada de sulzer_2.ipynb.

Toma las tablas del XER + las etiquetas y produce:
- TSKRSC (asignaciones RT_Labor con etiquetas)
- TSKRSC_DAILY (asignaciones explotadas por día calendario)
- Curve_Level_0..3 (curvas S acumuladas por nivel de agrupación)
- FRENTE (resumen por frente de trabajo)
"""
import pandas as pd

# Turnos de trabajo del calendario "0_SULZER 2T" (igual los 7 días, 18 h/día),
# tomados de la tabla CALENDAR del XER. Horas como flotantes desde medianoche.
WORK_PERIODS = [(1.0, 4.5), (5.0, 6.5), (8.0, 12.0), (13.0, 16.5), (17.0, 18.5), (20.0, 24.0)]


def to_num(series):
    """Convierte medidas con coma decimal (ej. '8,0000') a numérico."""
    return pd.to_numeric(
        series.astype(str).str.replace(',', '.', regex=False), errors='coerce'
    ).fillna(0)


def _day_work_hours(day, start, end):
    """Horas laborables de `day` (medianoche) que caen dentro de [start, end]."""
    day_offset_hr = (day - start.normalize()).total_seconds() / 3600
    span_lo = (start - start.normalize()).total_seconds() / 3600 - day_offset_hr
    span_hi = (end - start.normalize()).total_seconds() / 3600 - day_offset_hr
    return sum(
        max(0.0, min(p_hi, span_hi) - max(p_lo, span_lo))
        for p_lo, p_hi in WORK_PERIODS
    )


def split_daily(df, start_col='target_start_date', end_col='target_end_date_y',
                measure_cols=('target_qty', 'target_cost', 'act_reg_cost', 'remain_cost')):
    """Una fila por asignación-día, con `date` y las medidas escaladas por la
    proporción de horas laborables del calendario que caen en ese día
    (`day_hours`). Los totales por asignación se conservan."""
    df = df.copy()

    for col in measure_cols:
        df[col] = to_num(df[col])

    starts = pd.to_datetime(df[start_col], errors='coerce')
    ends = pd.to_datetime(df[end_col], errors='coerce')

    out_rows = []
    for i, (idx, row) in enumerate(df.iterrows()):
        start, end = starts.iloc[i], ends.iloc[i]

        if pd.isna(start) or pd.isna(end) or end <= start:
            r = row.copy()
            r['date'] = (end if pd.notna(end) else start).normalize()
            r['day_hours'] = 0.0
            out_rows.append(r)
            continue

        days = pd.date_range(start.normalize(), end.normalize(), freq='D')
        hours = [_day_work_hours(day, start, end) for day in days]
        total = sum(hours)
        if total == 0:
            # actividad completamente fuera de los turnos: repartir uniforme
            hours = [1.0] * len(days)
            total = float(len(days))

        for day, h in zip(days, hours):
            if h == 0:
                continue
            r = row.copy()
            r['date'] = day
            r['day_hours'] = h
            for col in measure_cols:
                r[col] = row[col] * h / total
            out_rows.append(r)

    return pd.DataFrame(out_rows).reset_index(drop=True)


def build_curve(df, group_col, label_col=None, measure_cols=('target_qty',),
                date_col='target_end_date_x', forecast_cols=(), pct_total_cols=None):
    """Curva(s) S acumulada(s) por group_col sobre una grilla diaria compartida
    que abarca todo el proyecto (los grupos que empiezan más tarde muestran 0
    en vez de estar ausentes).

    La primera medida es la principal y conserva los nombres de columna
    'value'/'cumulative'/'plan_pct'/'daily_pct'. Las medidas adicionales usan
    '<col>_value'/'<col>_cumulative'/'<col>_plan_pct'/'<col>_daily_pct'.

    forecast_cols: medidas a las que se añade el par '<pct>_fcst' donde cada
    fila toma el valor real de plan_pct/daily_pct del día siguiente (lookahead
    ingenuo). El último día de cada grupo queda en NaN.

    pct_total_cols: dict opcional medida -> medidas cuyos totales de grupo se
    suman para formar su denominador, ej. {'act_reg_cost': ('act_reg_cost',
    'remain_cost')} hace que los % reales se basen en el costo final
    pronosticado (FFC = real + restante) en vez del total real.
    """
    if isinstance(measure_cols, str):
        measure_cols = (measure_cols,)
    if isinstance(forecast_cols, str):
        forecast_cols = (forecast_cols,)
    pct_total_cols = pct_total_cols or {}
    primary, *extra = measure_cols

    df = df.copy()
    if label_col:
        df = df[df[label_col].notna()]

    df[date_col] = pd.to_datetime(df[date_col])
    df['date'] = df[date_col].dt.normalize()

    for col in measure_cols:
        df[col] = to_num(df[col])

    agg_kwargs = {'value': (primary, 'sum')}
    agg_kwargs.update({f'{col}_value': (col, 'sum') for col in extra})
    df_daily = df.groupby(['date', group_col], as_index=False).agg(**agg_kwargs)

    all_dates = pd.date_range(df_daily['date'].min(), df_daily['date'].max(), freq='D')
    groups = df_daily[group_col].unique()
    full_index = pd.MultiIndex.from_product([all_dates, groups], names=['date', group_col])

    df_curve = (
        df_daily.set_index(['date', group_col])
                .reindex(full_index, fill_value=0)
                .reset_index()
    )

    if label_col:
        label_map = df.drop_duplicates(group_col).set_index(group_col)[label_col]
        df_curve.insert(2, label_col, df_curve[group_col].map(label_map))

    df_curve = df_curve.sort_values(['date', group_col]).reset_index(drop=True)

    measure_col_names = [(primary, 'value', 'cumulative', 'plan_pct', 'daily_pct')] + [
        (col, f'{col}_value', f'{col}_cumulative', f'{col}_plan_pct', f'{col}_daily_pct')
        for col in extra
    ]

    # Primera pasada: acumulados y totales por grupo de cada medida, para que
    # el denominador de una medida pueda combinar totales de otras (FFC).
    group_totals = {}
    for measure, value_col, cum_col, _, _ in measure_col_names:
        df_curve[cum_col] = df_curve.groupby(group_col)[value_col].cumsum()
        group_totals[measure] = df_curve.groupby(group_col)[cum_col].transform('max')

    # plan_pct  = acumulado / denominador  (% completado acumulado)
    # daily_pct = valor     / denominador  (% del total hecho ese día)
    pct_cols_by_measure = {}
    for measure, value_col, cum_col, pct_col, daily_pct_col in measure_col_names:
        denom = sum(group_totals[m] for m in pct_total_cols.get(measure, (measure,)))
        df_curve[pct_col] = (df_curve[cum_col] / denom).fillna(0).round(4)
        df_curve[daily_pct_col] = (df_curve[value_col] / denom).fillna(0).round(4)
        pct_cols_by_measure[measure] = (pct_col, daily_pct_col)

    # Pronóstico: cada fila toma el valor de plan_pct/daily_pct del día siguiente.
    for measure_name in forecast_cols:
        pct_col, daily_pct_col = pct_cols_by_measure[measure_name]
        df_curve[f'{pct_col}_fcst'] = df_curve.groupby(group_col)[pct_col].shift(-1)
        df_curve[f'{daily_pct_col}_fcst'] = df_curve.groupby(group_col)[daily_pct_col].shift(-1)

    return df_curve


MEASURES = ('target_qty', 'target_cost', 'act_reg_cost', 'remain_cost')
CURVE_KWARGS = dict(
    date_col='date',
    measure_cols=MEASURES,
    forecast_cols=('target_cost',),
    pct_total_cols={'act_reg_cost': ('act_reg_cost', 'remain_cost')},
)


def build_frente_summary(df_taskrsrc_3, df_rsc_2):
    """Resumen por Frente: sumas de cantidad y costos (tabla Frente del PBI)."""
    df = df_taskrsrc_3.merge(
        df_rsc_2[['rsrc_id', 'Frente']], how='inner', on='rsrc_id'
    )
    df = df[df['Frente'].notna()]
    for col in ('target_qty', 'target_cost', 'act_reg_cost', 'remain_cost'):
        df[col] = to_num(df[col])
    out = (
        df.groupby('Frente', as_index=False)
          .agg(target_qty=('target_qty', 'sum'),
               act_reg_cost=('act_reg_cost', 'sum'),
               target_cost=('target_cost', 'sum'),
               remain_cost=('remain_cost', 'sum'))
          .sort_values('Frente')
          .reset_index(drop=True)
    )
    return out


def run_pipeline(tables, label_frames):
    """Ejecuta el pipeline completo del notebook. Devuelve dict de DataFrames
    con los mismos nombres de hoja que Resource_Curves.xlsx (+ FRENTE)."""
    df_wbs_label = label_frames['wbs_label']
    df_rsc_label = label_frames['rsc_label']
    df_task_label = label_frames['task_label']

    df_wbs = tables['PROJWBS'][['wbs_id', 'parent_wbs_id', 'wbs_short_name', 'wbs_name']].copy()
    df_task = tables['TASK'][['task_id', 'wbs_id', 'task_type', 'status_code', 'task_code',
                              'task_name', 'total_float_hr_cnt', 'target_drtn_hr_cnt',
                              'target_start_date', 'target_end_date']].copy()
    df_rsc = tables['RSRC'][['rsrc_id', 'rsrc_short_name', 'rsrc_name', 'rsrc_type']].copy()
    df_taskrsrc = tables['TASKRSRC'][['taskrsrc_id', 'task_id', 'rsrc_id', 'target_qty',
                                      'target_cost', 'act_reg_cost', 'remain_cost',
                                      'target_end_date', 'rsrc_type']].copy()
    df_acode = tables['ACTVCODE'].copy()

    # Merges con etiquetas (inner, como el notebook)
    df_task['task_code'] = df_task['task_code'].astype(str)
    df_task_label = df_task_label.copy()
    df_task_label['task_code'] = df_task_label['task_code'].astype(str)
    df_task_2 = df_task.merge(df_task_label, how='inner', on='task_code')

    df_wbs['wbs_name'] = df_wbs['wbs_name'].astype(str)
    df_wbs_label = df_wbs_label.copy()
    df_wbs_label['wbs_name'] = df_wbs_label['wbs_name'].astype(str)
    df_wbs_2 = df_wbs.merge(df_wbs_label, how='inner', on='wbs_name')

    df_rsc['rsrc_name'] = df_rsc['rsrc_name'].astype(str)
    df_rsc_label = df_rsc_label.copy()
    df_rsc_label['rsrc_name'] = df_rsc_label['rsrc_name'].astype(str)
    df_rsc_2 = df_rsc.merge(df_rsc_label, how='inner', on='rsrc_name')

    df_taskrsrc_2 = df_taskrsrc.merge(df_task_2, how='inner', on='task_id')
    df_taskrsrc_3 = df_taskrsrc_2.merge(df_wbs_2, how='inner', on='wbs_id')
    df_taskrsrc_3 = df_taskrsrc_3[df_taskrsrc_3['rsrc_type'] == 'RT_Labor']

    df_daily = split_daily(df_taskrsrc_3)

    df_curve = build_curve(df_daily, group_col='WBS PARENT NAME', **CURVE_KWARGS)
    df_curve_2 = build_curve(df_daily, group_col='wbs_name', label_col='WBS label2', **CURVE_KWARGS)
    df_curve_3 = build_curve(df_daily, group_col='wbs_name', label_col='WBS critico', **CURVE_KWARGS)

    df_total = df_daily.copy()
    df_total['_project'] = 'Total'
    df_curve_0 = build_curve(df_total, group_col='_project', **CURVE_KWARGS).drop(columns='_project')

    df_frente = build_frente_summary(df_taskrsrc_3, df_rsc_2)

    return {
        'RSC': df_rsc_2,
        'WBS': df_wbs_2,
        'ACODE': df_acode,
        'TSKRSC': df_taskrsrc_3,
        'TSKRSC_DAILY': df_daily,
        'TASK': df_task_2,
        'Curve_Level_0': df_curve_0,
        'Curve_Level_1': df_curve,
        'Curve_Level_2': df_curve_2,
        'Curve_Level_3': df_curve_3,
        'FRENTE': df_frente,
    }
