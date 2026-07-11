"""Lector de labels.xlsx (portado de sulzer_2.ipynb).

Hojas esperadas: wbs_label, rsc_label, task_label.
"""
import pandas as pd

SHEET_WBS = 'wbs_label'
SHEET_RSC = 'rsc_label'
SHEET_TASK = 'task_label'

WBS_COLS = ['wbs_name', 'WBS parent name', 'WBS label2', 'WBS critico']
RSC_COLS = ['rsrc_name', 'Frente']
TASK_COLS = ['task_code', 'WBS PARENT', 'WBS PARENT NAME']


def load_labels(file_obj):
    """Lee las tres hojas de labels.xlsx y devuelve un dict de DataFrames."""
    df_wbs_label = pd.read_excel(file_obj, sheet_name=SHEET_WBS)[WBS_COLS]
    df_rsc_label = pd.read_excel(file_obj, sheet_name=SHEET_RSC)[RSC_COLS]
    df_task_label = pd.read_excel(file_obj, sheet_name=SHEET_TASK)[TASK_COLS]
    return {
        'wbs_label': df_wbs_label,
        'rsc_label': df_rsc_label,
        'task_label': df_task_label,
    }
