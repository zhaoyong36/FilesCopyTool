from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('settings/', views.settings, name='settings'),
    path('add_path/', views.add_path, name='add_path'),
    path('delete_path/<int:path_id>/', views.delete_path, name='delete_path'),
    path('api/status/', views.api_status, name='api_status'),
    path('api/toggle/', views.api_toggle, name='api_toggle'),
]
