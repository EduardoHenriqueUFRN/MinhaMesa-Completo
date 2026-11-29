from django import forms
from django.contrib.auth import get_user_model

from .models import Jogo


Usuario = get_user_model()


class JogoForm(forms.ModelForm):

    class Meta:

        model = Jogo

        fields = [
            'nome',
            'descricao',
            'categoria',
            'quantidade',
        ]

        labels = {
            'nome': 'Nome do jogo',
            'descricao': 'Descrição',
            'categoria': 'Categoria',
            'quantidade': 'Quantidade total no acervo',
        }

        widgets = {
            'descricao': forms.Textarea(
                attrs={'rows': 4}
            ),
        }

    def clean_quantidade(self):

        quantidade = self.cleaned_data['quantidade']

        if self.instance.pk:

            unidades_ocupadas = (
                self.instance.unidades_alugadas
                + self.instance.unidades_em_sessao
            )

            if quantidade < unidades_ocupadas:

                raise forms.ValidationError(
                    f'Existem {unidades_ocupadas} unidades '
                    'ocupadas. A quantidade total não pode '
                    'ser menor que esse número.'
                )

        return quantidade


class RegistroBaseForm(forms.Form):

    #Aluguel e Sessao usam os mesmos dois campos (cliente e jogo)
    #Por isso a lógica fica aqui e os dois forms só herdam

    cliente = forms.ModelChoiceField(
        queryset=Usuario.objects.none(),
        label='Cliente'
    )

    jogo = forms.ModelChoiceField(
        queryset=Jogo.objects.all(),
        label='Jogo'
    )

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['cliente'].queryset = Usuario.objects.filter(
            perfil__tipo='cliente'
        ).order_by('username')

        self.fields['jogo'].queryset = Jogo.objects.order_by('nome')

    def clean_jogo(self):

        jogo = self.cleaned_data['jogo']

        #quantidade_disponivel é uma @property, por isso a checagem é feita aqui
        if jogo.quantidade_disponivel <= 0:

            raise forms.ValidationError(
                'Não há unidades disponíveis deste jogo.'
            )

        return jogo


class SessaoForm(RegistroBaseForm):

    pass


class AluguelForm(RegistroBaseForm):

    pass
