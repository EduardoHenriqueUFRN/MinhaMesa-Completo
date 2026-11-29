from django.db import models
from django.conf import settings

#Criei uma classe chamada Perfil
#Guarda as informações extras de cada usuario
#Ela acrescenta o tipo de usuário e o telefone
#Esse models.Model cria uma tabela no banco de dados


class Perfil(models.Model):

    TIPOS_USUARIO = [
        ('cliente', 'Cliente'),
        ('funcionario','Funcionário'),
    ]

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    #Liga cada perfil a um usuario
    #models.cascade serve pra apagar o perfil se o usuario for apagado
    #onetoonefield diz que cada usuário terá um único perfil
    tipo = models.CharField(
        max_length=20,
        choices=TIPOS_USUARIO,
        default='cliente'
    )
    #guarda se é cliente ou funcionario, so aceita essas duas opções que criei
    #se nao for informado, por padrão é cliente
    telefone = models.CharField(
        max_length=20,
        unique=True
    )
    #Guarda o número do usuário
    #Verifica se o número é unico para cada usuário, evita repetição

    def __str__(self):
        return f'{self.usuario.first_name} - {self.get_tipo_display()}'
    #Ele vai retornar algo do tipo "Eduardo" - Cliente
    #Entao me retorna nome e o tipo do usuário
