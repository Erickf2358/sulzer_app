import django
from django.http import FileResponse
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Snapshot
from .services import dashboard as dashboard_svc
from .services import excel_export
from .services import ingest


@api_view(['GET'])
def health(request):
    return Response({
        'estado': 'ok',
        'mensaje': 'Backend Sulzer en línea',
        'django': django.get_version(),
    })


def _snapshot_summary(snapshot):
    return {
        'id': snapshot.pk,
        'creado': snapshot.created_at.isoformat(),
        'archivo_labels': snapshot.labels_name,
        'archivo_xer': snapshot.xer_name,
        'fecha_exportacion': snapshot.export_date,
        'proyecto': snapshot.project_name,
        'stats': snapshot.stats,
    }


@api_view(['GET', 'POST'])
def snapshots(request):
    if request.method == 'GET':
        return Response([_snapshot_summary(s) for s in Snapshot.objects.all()])

    labels_upload = request.FILES.get('labels')
    xer_upload = request.FILES.get('avances')
    if not labels_upload or not xer_upload:
        return Response(
            {'error': 'Debe adjuntar ambos archivos: "labels" (xlsx) y "avances" (txt/xer).'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    snapshot, error = ingest.create_snapshot(labels_upload, xer_upload)
    if error:
        return Response({'error': error}, status=status.HTTP_400_BAD_REQUEST)

    return Response(_snapshot_summary(snapshot), status=status.HTTP_201_CREATED)


@api_view(['GET'])
def snapshot_debug(request, pk):
    """Verificación: filas y totales de cada DataFrame persistido."""
    try:
        snapshot = Snapshot.objects.get(pk=pk)
    except Snapshot.DoesNotExist:
        return Response({'error': 'Snapshot no encontrado.'}, status=status.HTTP_404_NOT_FOUND)

    frames = {}
    for blob in snapshot.frames.all():
        frames[blob.name] = {'filas': blob.rows, 'columnas': blob.cols}

    df_frente = snapshot.load_frame('FRENTE')
    curve0 = snapshot.load_frame('Curve_Level_0')
    return Response({
        'id': snapshot.pk,
        'frames': frames,
        'totales_frente': {
            'target_qty': float(df_frente['target_qty'].sum()),
            'target_cost': float(df_frente['target_cost'].sum()),
            'act_reg_cost': float(df_frente['act_reg_cost'].sum()),
            'remain_cost': float(df_frente['remain_cost'].sum()),
        },
        'curva_total': {
            'fechas': int(len(curve0)),
            'primera_fecha': str(curve0['date'].min()),
            'ultima_fecha': str(curve0['date'].max()),
            'target_cost_final': float(curve0['target_cost_cumulative'].max()),
            'act_reg_cost_final': float(curve0['act_reg_cost_cumulative'].max()),
        },
    })


@api_view(['GET'])
def snapshot_latest(request):
    snapshot = Snapshot.objects.first()
    if snapshot is None:
        return Response({'error': 'Aún no se han cargado datos.'}, status=status.HTTP_404_NOT_FOUND)
    return Response(_snapshot_summary(snapshot))


@api_view(['GET'])
def snapshot_excel(request, pk):
    """Descarga Resource_Curves.xlsx (mismas 10 hojas que el notebook)."""
    try:
        snapshot = Snapshot.objects.get(pk=pk)
    except Snapshot.DoesNotExist:
        return Response({'error': 'Snapshot no encontrado.'}, status=status.HTTP_404_NOT_FOUND)

    buffer = excel_export.build_excel(snapshot)
    return FileResponse(
        buffer,
        as_attachment=True,
        filename=f'Resource_Curves_carga_{snapshot.pk}.xlsx',
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )


@api_view(['GET'])
def dashboard(request):
    snapshot_id = request.GET.get('snapshot')
    if snapshot_id:
        snapshot = Snapshot.objects.filter(pk=snapshot_id).first()
    else:
        snapshot = Snapshot.objects.first()
    if snapshot is None:
        return Response({'error': 'Aún no se han cargado datos.'}, status=status.HTTP_404_NOT_FOUND)

    fecha = request.GET.get('date')
    return Response(dashboard_svc.build_dashboard(snapshot, fecha))
