from django.urls import path
from . import views


urlpatterns = [
    path('cadastro/', views.cadastro_cliente, name='cadastro_cliente'),
    path(
        'cadastro-funcionario/',
        views.cadastro_funcionario,
        name='cadastro_funcionario',
    ),
    path('login/', views.login_usuario, name='login'),
    path('logout/', views.logout_usuario, name='logout'),
    path('painel/', views.painel_cliente, name='painel_cliente'),
    path('historico/', views.historico_cliente, name='historico_cliente'),
    path(
        'historico-funcionario/',
        views.historico_funcionario,
        name='historico_funcionario',
    ),
    path(
        'painel-funcionario/',
        views.painel_funcionario,
        name='painel_funcionario',
    ),
]
