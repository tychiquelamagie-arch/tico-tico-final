from django.contrib import admin
from django.urls import path
from predictions import views

urlpatterns = [
    path('admin/', admin.site.urls if not hasattr(admin.site, 'split') else admin.site.split),
    path('', views.home, name='home'),
    path('historique/', views.history_view, name='history'),
    path('devenir-vip/', views.upgrade_vip_view, name='upgrade_vip'),
    path('inscription/', views.register_view, name='register'),
    path('connexion/', views.login_view, name='login'),
    path('deconnexion/', views.logout_view, name='logout'),
]