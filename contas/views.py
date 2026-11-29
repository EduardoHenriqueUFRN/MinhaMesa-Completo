from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from .forms import CadastroClienteForm, CadastroFuncionarioForm
from locadora.models import Jogo, Aluguel, Sessao


def login_usuario(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        senha = request.POST.get('password')

        usuario_autenticado = authenticate(
            request,
            username=username,
            password=senha,
        )

        if usuario_autenticado is None:
            return render(
                request,
                'contas/login.html',
                {'erro': 'Usuário ou senha incorretos.'},
            )

        login(request, usuario_autenticado)
        perfil = getattr(usuario_autenticado, 'perfil', None)

        if perfil is not None and perfil.tipo == 'funcionario':
            return redirect('painel_funcionario')

        return redirect('painel_cliente')

    return render(request, 'contas/login.html')


def logout_usuario(request):
    if request.method == 'POST':
        logout(request)

    return redirect('login')


@login_required
def painel_cliente(request):
    perfil = getattr(request.user, 'perfil', None)

    if perfil is not None and perfil.tipo == 'funcionario':
        return redirect('painel_funcionario')

    usuario = request.user
    contexto = {
        'usuario': usuario,
        'alugueis': usuario.alugueis.select_related('jogo').all(),
        'sessoes': usuario.sessoes.select_related('jogo').all(),
    }

    return render(request, 'contas/painel_cliente.html', contexto)


@login_required
def painel_funcionario(request):
    perfil = getattr(request.user, 'perfil', None)

    if perfil is None or perfil.tipo != 'funcionario':
        return redirect('painel_cliente')

    jogos = Jogo.objects.all()
    alugueis = Aluguel.objects.filter(
        data_devolucao__isnull=True
    ).select_related('cliente', 'jogo')
    sessoes = Sessao.objects.filter(
        encerramento__isnull=True
    ).select_related('cliente', 'jogo')

    contexto = {
        'usuario': request.user,
        'jogos': jogos,
        'alugueis': alugueis,
        'sessoes': sessoes,
        'total_jogos': jogos.count(),
        'total_alugueis': alugueis.count(),
        'total_sessoes': sessoes.count(),
    }

    return render(request, 'contas/painel_funcionario.html', contexto)


def cadastro_cliente(request):
    if request.method == 'POST':
        form = CadastroClienteForm(request.POST)

        if form.is_valid():
            form.save()
            return render(request, 'contas/cadastro_sucesso.html')
    else:
        form = CadastroClienteForm()

    return render(request, 'contas/cadastro.html', {'form': form})


@login_required
def cadastro_funcionario(request):
    perfil = getattr(request.user, 'perfil', None)

    if perfil is None or perfil.tipo != 'funcionario':
        return redirect('painel_cliente')

    if request.method == 'POST':
        form = CadastroFuncionarioForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('painel_funcionario')
    else:
        form = CadastroFuncionarioForm()

    return render(
        request,
        'contas/cadastro_funcionario.html',
        {'form': form},
    )
