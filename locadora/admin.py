
from django.contrib import admin
from .models import Jogo, Aluguel, Sessao


@admin.register(Jogo)
class JogoAdmin(admin.ModelAdmin):

    list_display = (
        'nome',
        'categoria',
        'quantidade',
        'quantidade_disponivel',
    )

    search_fields = ('nome', 'categoria')

    list_filter = ('categoria',)


@admin.register(Aluguel)
class AluguelAdmin(admin.ModelAdmin):

    list_display = (
        'cliente',
        'jogo',
        'data_retirada',
        'prazo_devolucao',
        'ativo',
        'atrasado',
    )

    search_fields = (
        'cliente__username',
        'jogo__nome',
    )


@admin.register(Sessao)
class SessaoAdmin(admin.ModelAdmin):

    list_display = (
        'cliente',
        'jogo',
        'inicio',
        'fim_previsto',
        'ativa',
    )

    search_fields = (
        'cliente__username',
        'jogo__nome',
    )
