
from django.urls import path

from . import views


urlpatterns = [

    path(
        'jogos/',
        views.lista_jogos,
        name='lista_jogos'
    ),

    path(
        'jogos/cadastrar/',
        views.cadastrar_jogo,
        name='cadastrar_jogo'
    ),

    path(
        'jogos/editar/<int:id>/',
        views.editar_jogo,
        name='editar_jogo'
    ),

    path(
        'jogos/excluir/<int:id>/',
        views.excluir_jogo,
        name='excluir_jogo'
    ),

    path(
        'sessoes/cadastrar/',
        views.cadastrar_sessao,
        name='cadastrar_sessao'
    ),

    path(
        'sessoes/encerrar/<int:id>/',
        views.encerrar_sessao,
        name='encerrar_sessao'
    ),

    path(
        'alugueis/cadastrar/',
        views.cadastrar_aluguel,
        name='cadastrar_aluguel'
    ),

    path(
        'alugueis/devolver/<int:id>/',
        views.devolver_aluguel,
        name='devolver_aluguel'
    ),

]
