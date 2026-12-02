from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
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

    #o painel mostra só o que está em andamento; o histórico fica em outra página
    alugueis_abertos = usuario.alugueis.filter(
        data_devolucao__isnull=True
    ).select_related('jogo').order_by('-data_retirada')

    sessoes_abertas = usuario.sessoes.filter(
        encerramento__isnull=True
    ).select_related('jogo').order_by('-inicio')

    contexto = {
        'usuario': usuario,
        'alugueis': alugueis_abertos,
        'sessoes': sessoes_abertas,
        'total_historico': usuario.alugueis.filter(
            data_devolucao__isnull=False
        ).count(),
    }

    return render(request, 'contas/painel_cliente.html', contexto)


@login_required
def historico_cliente(request):
    perfil = getattr(request.user, 'perfil', None)

    if perfil is not None and perfil.tipo == 'funcionario':
        return redirect('historico_funcionario')

    #cliente vê só o histórico de aluguéis já devolvidos (não vê sessões finalizadas)
    alugueis = request.user.alugueis.filter(
        data_devolucao__isnull=False
    ).select_related('jogo').order_by('-data_devolucao')

    #Paginator divide a lista em páginas de 10 itens
    pagina = Paginator(alugueis, 10).get_page(request.GET.get('pagina'))

    return render(
        request,
        'contas/historico_cliente.html',
        {'usuario': request.user, 'pagina': pagina},
    )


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
        'total_historico_alugueis': Aluguel.objects.filter(
            data_devolucao__isnull=False
        ).count(),
        'total_historico_sessoes': Sessao.objects.filter(
            encerramento__isnull=False
        ).count(),
        'alugueis': alugueis,
        'sessoes': sessoes,
        'total_jogos': jogos.count(),
        'total_alugueis': alugueis.count(),
        'total_sessoes': sessoes.count(),
    }

    return render(request, 'contas/painel_funcionario.html', contexto)


@login_required
def historico_funcionario(request):
    perfil = getattr(request.user, 'perfil', None)

    if perfil is None or perfil.tipo != 'funcionario':
        return redirect('painel_cliente')

    #a mesma página tem duas abas: ?aba=alugueis (padrão) ou ?aba=sessoes
    aba = request.GET.get('aba', 'alugueis')
    if aba not in ('alugueis', 'sessoes'):
        aba = 'alugueis'

    if aba == 'sessoes':
        itens = Sessao.objects.filter(
            encerramento__isnull=False
        ).select_related('cliente', 'cliente__perfil', 'jogo').order_by('-encerramento')
    else:
        itens = Aluguel.objects.filter(
            data_devolucao__isnull=False
        ).select_related('cliente', 'cliente__perfil', 'jogo').order_by('-data_devolucao')

    pagina = Paginator(itens, 10).get_page(request.GET.get('pagina'))

    return render(
        request,
        'contas/historico_funcionario.html',
        {
            'usuario': request.user,
            'aba': aba,
            'pagina': pagina,
            'total_alugueis': Aluguel.objects.filter(
                data_devolucao__isnull=False
            ).count(),
            'total_sessoes': Sessao.objects.filter(
                encerramento__isnull=False
            ).count(),
        },
    )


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
