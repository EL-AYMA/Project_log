from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('upload/', views.upload_logs, name='upload'),
    path('logs/', views.logs_view, name='logs'),
    path('services/', views.services_view, name='services'),
    path('servers/', views.servers_view, name='servers'),
    path('users/', views.users_view, name='users'),
    path('export/', views.export_logs, name='export'),
]