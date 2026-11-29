from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction

from .models import Perfil


Usuario = get_user_model()


class CadastroClienteForm(UserCreationForm):
    tipo_perfil = 'cliente'

    first_name = forms.CharField(max_length=150, label='Nome')
    last_name = forms.CharField(max_length=150, label='Sobrenome')
    email = forms.EmailField(label='E-mail')
    telefone = forms.CharField(max_length=20, label='Telefone')

    class Meta:
        model = Usuario
        fields = ['username', 'first_name', 'last_name', 'email']

    def clean_telefone(self):
        telefone = self.cleaned_data['telefone']

        if Perfil.objects.filter(telefone=telefone).exists():
            raise forms.ValidationError(
                'Este telefone já está cadastrado.'
            )

        return telefone

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.first_name = self.cleaned_data['first_name']
        usuario.last_name = self.cleaned_data['last_name']
        usuario.email = self.cleaned_data['email']

        if not commit:
            return usuario

        with transaction.atomic():
            usuario.save()
            Perfil.objects.create(
                usuario=usuario,
                telefone=self.cleaned_data['telefone'],
                tipo=self.tipo_perfil,
            )

        return usuario


class CadastroFuncionarioForm(CadastroClienteForm):
    tipo_perfil = 'funcionario'
