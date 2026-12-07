
from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta


class Jogo(models.Model):

    nome = models.CharField(max_length=100)
    descricao = models.TextField()
    categoria = models.CharField(max_length=50)
    quantidade = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.nome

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

    class Meta:
        verbose_name = "Aluguel"
        verbose_name_plural = "Aluguéis"

    def __str__(self):
        return f'{self.cliente} - {self.jogo}'

    @property
    def prazo_devolucao(self):
        return self.data_retirada + timedelta(days=7)

    @property
    def ativo(self):
        return self.data_devolucao is None

    @property
    def atrasado(self):

        if self.data_devolucao is not None:
            return self.data_devolucao > self.prazo_devolucao

        return timezone.now() > self.prazo_devolucao

    @property
    def devolvido_no_prazo(self):

        if self.data_devolucao is None:
            return None

        return self.data_devolucao <= self.prazo_devolucao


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

    class Meta:
        verbose_name = "Sessão"
        verbose_name_plural = "Sessões"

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
