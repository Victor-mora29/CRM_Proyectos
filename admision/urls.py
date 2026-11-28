from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('perfil/', views.perfil_usuario, name='perfil'),
    path('perfil/password/', auth_views.PasswordChangeView.as_view(template_name='registration/password_change_form.html', success_url='/perfil/'), name='password_change'),
    
    # Interesados (Leads)
    path('interesados/', views.lista_postulantes, name='lista_postulantes'),
    path('interesados/nuevo/', views.persona_create, name='persona_create'),
    path('interesados/<int:pk>/', views.persona_detail, name='persona_detail'),
    path('interesados/editar/<int:pk>/', views.persona_update, name='persona_update'),
    path('interesados/eliminar/<int:pk>/', views.persona_delete, name='persona_delete'),
    
    # Formulario Público
    path('postula/', views.formulario_publico, name='formulario_publico'),
    
    # Kanban
    path('kanban/', views.tablero_kanban, name='kanban'),

    # Postulaciones
    path('postulaciones/', views.lista_postulaciones, name='lista_postulaciones'),
    path('postulaciones/nueva/', views.postulacion_create, name='postulacion_create'),
    path('postulaciones/editar/<int:pk>/', views.postulacion_update, name='postulacion_update'),
    
    # Recuperación
    path('password_reset/', auth_views.PasswordResetView.as_view(template_name='registration/password_reset_form.html'), name='password_reset'),
]