import io

import pandas as pd
from django.db import models


def _snapshot_upload_path(instance, filename):
    return f'snapshots/{instance.pk or "nuevo"}/{filename}'


class Snapshot(models.Model):
    """Una carga de datos: labels.xlsx + avances.txt (XER) y sus resultados."""

    created_at = models.DateTimeField(auto_now_add=True)
    labels_file = models.FileField(upload_to=_snapshot_upload_path)
    xer_file = models.FileField(upload_to=_snapshot_upload_path)
    labels_name = models.CharField(max_length=255)
    xer_name = models.CharField(max_length=255)
    export_date = models.CharField(max_length=32, blank=True)  # fecha del ERMHDR
    project_name = models.CharField(max_length=255, blank=True)
    stats = models.JSONField(default=dict)  # tablas detectadas, filas, bad_rows

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Snapshot {self.pk} ({self.created_at:%Y-%m-%d %H:%M})'

    def save_frame(self, name, df):
        """Guarda un DataFrame como blob JSON asociado a este snapshot."""
        payload = df.to_json(orient='split', date_format='iso')
        DataFrameBlob.objects.update_or_create(
            snapshot=self, name=name,
            defaults={'payload': payload, 'rows': len(df), 'cols': len(df.columns)},
        )

    def load_frame(self, name):
        blob = self.frames.get(name=name)
        return pd.read_json(io.StringIO(blob.payload), orient='split')


class DataFrameBlob(models.Model):
    """DataFrame serializado (orient='split') persistido en SQLite."""

    snapshot = models.ForeignKey(Snapshot, on_delete=models.CASCADE, related_name='frames')
    name = models.CharField(max_length=64)
    payload = models.TextField()
    rows = models.IntegerField()
    cols = models.IntegerField()

    class Meta:
        unique_together = [('snapshot', 'name')]

    def __str__(self):
        return f'{self.snapshot_id}:{self.name} ({self.rows}x{self.cols})'
