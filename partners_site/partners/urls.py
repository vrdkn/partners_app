from django.urls import path
from django.contrib.auth import views as auth_views
from django.shortcuts import redirect
from . import views

def custom_logout(request):
    from django.contrib.auth import logout
    logout(request)
    return redirect('login')

def profile_redirect(request):
    return redirect('partner_list')

urlpatterns = [
    path('', views.partner_list, name='partner_list'),
    path('login/', auth_views.LoginView.as_view(template_name='partners/login.html'), name='login'),
    path('logout/', custom_logout, name='logout'),
    path('accounts/profile/', profile_redirect, name='profile'),
    path('add/', views.partner_add, name='partner_add'),
    path('edit/<int:pk>/', views.partner_edit, name='partner_edit'),
    path('delete/<int:pk>/', views.partner_delete, name='partner_delete'),
    path('export/', views.export_csv, name='export_csv'),
    path('material/', views.material_calc, name='material_calc'),
    path('logs/', views.activity_log, name='activity_log'),
]