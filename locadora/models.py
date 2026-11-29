from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta

#o Models serve para criar tabelas e Campos
#Timezone serve para data e hora no formato que o django reconhece
#TTimedelta reoresenta um intervalo de tempo


class Jogo(models.Model):
    #Cada classe herda esse models que Vira uma tabela

    nome = models.CharField(max_length=100)

    descricao = models.TextField()

    categoria = models.CharField(max_length=50)

    quantidade = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.nome

    #Essa classe guarda o nome do jogo
    #nome tem limite de 100 mas a descricao com TextfField nao
    # O PositiveInteeferField guarda numeros inteiros positivos, aplica 1 se nao informar uma quantidade
    #O def __str__  retorna o nome para o admin, ao inves de "JogoObject(1)"

    @property
    def unidades_alugadas(self):

        return self.alugueis.filter(
            data_devolucao__isnull=True
        ).count()

    @property
    def unidades_em_sessao(self):

        sessoes = self.sessoes.filter(
            encerramento__isnull=True
        )

        quantidade_em_uso = 0

        for sessao in sessoes:

            if sessao.ativa:
                quantidade_em_uso += 1

        return quantidade_em_uso

    @property
    def quantidade_disponivel(self):

        return max(
            0,
            self.quantidade
            - self.unidades_alugadas
            - self.unidades_em_sessao
        )


class Aluguel(models.Model):

    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='alugueis'
    )

    jogo = models.ForeignKey(
        Jogo,
        on_delete=models.PROTECT,
        related_name='alugueis'
    )

    data_retirada = models.DateTimeField(
        default=timezone.now
    )

    data_devolucao = models.DateTimeField(
        null=True,
        blank=True
    )

    @property
    def prazo_devolucao(self):

        return self.data_retirada + timedelta(days=7)

    @property
    def ativo(self):

        return self.data_devolucao is None

    @property
    def atrasado(self):

        return (
            self.ativo
            and timezone.now() > self.prazo_devolucao
        )

    def __str__(self):

        return f'{self.cliente} - {self.jogo}'

#Essa classe representa um jogo emprestado
#o ForeignKey liga cada aluguel a um usuario, posso ter varios alugueis
#O AUTH_USER_MODEL impede de apagar um usuario que tem aluguel ativo
#O jogo = models... liga o aluguel a um jogo, o protect serve pra impedir que apague um jogo ligado a um aluguel
#DateTimeField guarda data e hora do jogo retirado
#Os métodos: um soma 7 dias na data de retirada e o outro verifica se o jogj foi devolvido


class Sessao(models.Model):

    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='sessoes'
    )

    jogo = models.ForeignKey(
        Jogo,
        on_delete=models.PROTECT,
        related_name='sessoes'
    )

    inicio = models.DateTimeField(
        default=timezone.now
    )

    encerramento = models.DateTimeField(
        null=True,
        blank=True
    )

    @property
    def fim_previsto(self):

        return self.inicio + timedelta(hours=4)

    @property
    def tempo_restante(self):

        if self.encerramento is not None:
            return timedelta(0)

        restante = self.fim_previsto - timezone.now()

        return max(restante, timedelta(0))

    @property
    def ativa(self):

        return (
            self.encerramento is None
            and timezone.now() < self.fim_previsto
        )

    def __str__(self):

        return f'Sessão de {self.cliente} - {self.jogo}'
