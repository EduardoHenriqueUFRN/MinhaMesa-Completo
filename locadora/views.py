from django.shortcuts import render, redirect, get_object_or_404

from django.contrib import messages

from django.contrib.auth.decorators import login_required

from django.db.models import ProtectedError, Q

from django.utils import timezone

from .models import Jogo, Aluguel, Sessao
from .forms import JogoForm, SessaoForm, AluguelForm


def verificar_funcionario(request):

    perfil = getattr(request.user, 'perfil', None)

    return perfil is not None and perfil.tipo == 'funcionario'


#---------------- ACERVO (cliente e funcionário) ----------------

@login_required
def lista_jogos(request):

    pesquisa = request.GET.get('busca', '')

    jogos = Jogo.objects.all().order_by('nome')

    #Q permite usar "OU": procura no nome ou na categoria
    if pesquisa:

        jogos = jogos.filter(
            Q(nome__icontains=pesquisa)
            | Q(categoria__icontains=pesquisa)
        )

    funcionario = verificar_funcionario(request)

    return render(
        request,
        'locadora/lista_jogos.html',
        {
            'jogos': jogos,
            'funcionario': funcionario,
            'pesquisa': pesquisa,
        }
    )


#---------------- JOGOS (só funcionário) ----------------

@login_required
def cadastrar_jogo(request):

    if not verificar_funcionario(request):
        return redirect('painel_cliente')

    if request.method == 'POST':

        form = JogoForm(request.POST)

        if form.is_valid():

            form.save()

            return redirect('lista_jogos')

    else:

        form = JogoForm()

    return render(
        request,
        'locadora/cadastrar_jogo.html',
        {'form': form}
    )


@login_required
def editar_jogo(request, id):

    if not verificar_funcionario(request):
        return redirect('painel_cliente')

    jogo = get_object_or_404(Jogo, id=id)

    if request.method == 'POST':

        form = JogoForm(request.POST, instance=jogo)

        if form.is_valid():

            form.save()

            return redirect('lista_jogos')

    else:

        form = JogoForm(instance=jogo)

    return render(
        request,
        'locadora/editar_jogo.html',
        {'form': form, 'jogo': jogo}
    )


@login_required
def excluir_jogo(request, id):

    if not verificar_funcionario(request):
        return redirect('painel_cliente')

    jogo = get_object_or_404(Jogo, id=id)

    if request.method == 'POST':

        try:
            jogo.delete()
        except ProtectedError:
            return render(
                request,
                'locadora/excluir_jogo.html',
                {
                    'jogo': jogo,
                    'erro': 'Este jogo não pode ser excluído porque '
                            'está vinculado a aluguéis ou sessões.'
                }
            )

        return redirect('lista_jogos')

    return render(
        request,
        'locadora/excluir_jogo.html',
        {'jogo': jogo}
    )


#---------------- SESSÕES (só funcionário) ----------------

@login_required
def cadastrar_sessao(request):

    if not verificar_funcionario(request):
        return redirect('painel_cliente')

    if request.method == 'POST':

        form = SessaoForm(request.POST)

        if form.is_valid():

            #o form comum não salva sozinho, então criamos a Sessao à mão
            Sessao.objects.create(
                cliente=form.cleaned_data['cliente'],
                jogo=form.cleaned_data['jogo']
            )

            messages.success(request, 'Sessão iniciada (4 horas).')

            return redirect('painel_funcionario')

    else:

        form = SessaoForm()

    return render(
        request,
        'locadora/cadastrar_sessao.html',
        {'form': form}
    )


@login_required
def encerrar_sessao(request, id):

    if not verificar_funcionario(request):
        return redirect('painel_cliente')

    sessao = get_object_or_404(Sessao, id=id)

    #só aceita POST e só encerra se ainda não foi encerrada
    if request.method == 'POST' and sessao.encerramento is None:

        sessao.encerramento = timezone.now()
        sessao.save()

        messages.success(request, 'Sessão encerrada.')

    return redirect('painel_funcionario')


#---------------- ALUGUÉIS (só funcionário) ----------------

@login_required
def cadastrar_aluguel(request):

    if not verificar_funcionario(request):
        return redirect('painel_cliente')

    if request.method == 'POST':

        form = AluguelForm(request.POST)

        if form.is_valid():

            Aluguel.objects.create(
                cliente=form.cleaned_data['cliente'],
                jogo=form.cleaned_data['jogo']
            )

            messages.success(request, 'Aluguel registrado (7 dias).')

            return redirect('painel_funcionario')

    else:

        form = AluguelForm()

    return render(
        request,
        'locadora/cadastrar_aluguel.html',
        {'form': form}
    )


@login_required
def devolver_aluguel(request, id):

    if not verificar_funcionario(request):
        return redirect('painel_cliente')

    aluguel = get_object_or_404(Aluguel, id=id)

    #só aceita POST e só devolve se ainda não foi devolvido
    if request.method == 'POST' and aluguel.data_devolucao is None:

        aluguel.data_devolucao = timezone.now()
        aluguel.save()

        messages.success(request, 'Devolução registrada.')

    return redirect('painel_funcionario')
