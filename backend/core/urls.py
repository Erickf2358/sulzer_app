from django.urls import path

from . import views

urlpatterns = [
    path('health/', views.health, name='health'),
    path('snapshots/', views.snapshots, name='snapshots'),
    path('snapshots/latest/', views.snapshot_latest, name='snapshot-latest'),
    path('snapshots/<int:pk>/debug/', views.snapshot_debug, name='snapshot-debug'),
    path('snapshots/<int:pk>/excel/', views.snapshot_excel, name='snapshot-excel'),
    path('dashboard/', views.dashboard, name='dashboard'),
]
