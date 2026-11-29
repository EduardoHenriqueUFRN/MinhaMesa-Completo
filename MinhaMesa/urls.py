from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView


urlpatterns = [

    #abrir o site na raiz leva direto para o login
    path('', RedirectView.as_view(pattern_name='login')),

    path('admin/', admin.site.urls),

    path('contas/', include('contas.urls')),

    path('locadora/', include('locadora.urls')),

]
