from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.db import transaction
from django.core.paginator import Paginator
from django.utils import timezone
from .forms import (
    OrcamentoForm, OrcamentoWizardForm, ItemCatalogoForm, 
    ItemPersonalizadoForm, ItemControladoraForm, ItemEstruturaForm, ItemGarantiaForm
)
from .utils import gerar_pdf_orcamento
from core.models import (
    Orcamento, ItemOrcamento, Vendedor, Painel, Controladora
)
from core.utils import (
    formatar_moeda_br, calcular_receive_cards, calcular_personalizado_m2,
    calcular_frete_despesas, get_tipo_item_display
)
import json


@login_required
def orcamento_novo(request):
    """View principal para criação de orçamento (wizard)"""
    
    if request.method == 'POST':
        form = OrcamentoWizardForm(request.POST)
        
        if form.is_valid():
            try:
                with transaction.atomic():
                    # Cria o orçamento
                    orcamento = Orcamento.objects.create(
                        cliente_nome=form.cleaned_data['cliente_nome'],
                        vendedor=form.cleaned_data['vendedor'],
                        desconto_percent=form.cleaned_data['desconto_percent'],
                        distancia_km_ida=form.cleaned_data['distancia_km_ida'],
                        horas_viagem_ida=form.cleaned_data['horas_viagem_ida'],
                        criado_por=request.user
                    )
                    
                    # Processa os itens do orçamento (vêm como JSON)
                    itens_json = request.POST.get('itens_orcamento', '[]')
                    itens_data = json.loads(itens_json)
                    
                    for item_data in itens_data:
                        criar_item_orcamento(orcamento, item_data)
                    
                    # Adiciona itens automáticos
                    adicionar_itens_automaticos(orcamento, form.cleaned_data)
                    
                    messages.success(request, f'Orçamento {orcamento.numero} criado com sucesso!')
                    return redirect('orcamentos:orcamento_detalhe', pk=orcamento.pk)
                    
            except Exception as e:
                messages.error(request, f'Erro ao criar orçamento: {str(e)}')
        else:
            messages.error(request, 'Por favor, corrija os erros no formulário.')
    
    else:
        form = OrcamentoWizardForm()
    
    context = {
        'form': form,
        'vendedores': Vendedor.objects.all(),
        'paineis': Painel.objects.all(),
        'controladoras': Controladora.objects.all(),
    }
    
    return render(request, 'orcamentos/orcamento_novo.html', context)


def criar_item_orcamento(orcamento, item_data):
    """Cria um item do orçamento baseado nos dados"""
    tipo = item_data.get('tipo')
    
    if tipo == 'gabinete_catalogo':
        painel = Painel.objects.get(pk=item_data['painel_id'])
        quantidade = item_data['quantidade']
        
        ItemOrcamento.objects.create(
            orcamento=orcamento,
            tipo=tipo,
            descricao=f"{painel.modelo} - {painel.tipo} {painel.pixel_pitch}",
            quantidade=quantidade,
            unidade='un',
            preco_unit=painel.preco_gabinete,
            painel=painel
        )
    
    elif tipo == 'gabinete_personalizado':
        painel = Painel.objects.get(pk=item_data['painel_id'])
        largura_m = item_data['largura_m']
        altura_m = item_data['altura_m']
        
        area_m2, preco_m2, valor_total = calcular_personalizado_m2(painel, largura_m, altura_m)
        
        ItemOrcamento.objects.create(
            orcamento=orcamento,
            tipo=tipo,
            descricao=f"{painel.modelo} - {painel.tipo} {painel.pixel_pitch} (Personalizado)",
            quantidade=1,
            unidade='m²',
            preco_unit=preco_m2,
            painel=painel,
            largura_m=largura_m,
            altura_m=altura_m,
            area_m2=area_m2
        )
    
    elif tipo == 'controladora':
        controladora = Controladora.objects.get(pk=item_data['controladora_id'])
        quantidade = item_data['quantidade']
        
        ItemOrcamento.objects.create(
            orcamento=orcamento,
            tipo=tipo,
            descricao=controladora.modelo,
            quantidade=quantidade,
            unidade='un',
            preco_unit=controladora.preco
        )


def adicionar_itens_automaticos(orcamento, form_data):
    """Adiciona itens automáticos ao orçamento"""
    
    # Calcula receive cards necessários
    qtd_receive_cards = 0
    itens_gabinetes = orcamento.itens.filter(
        tipo__in=['gabinete_catalogo', 'gabinete_personalizado']
    )
    
    for item in itens_gabinetes:
        if item.tipo == 'gabinete_catalogo':
            qtd_receive_cards += int(item.quantidade)
        elif item.tipo == 'gabinete_personalizado':
            qtd = calcular_receive_cards(
                item.painel, item.largura_m, item.altura_m
            )
            qtd_receive_cards += qtd
    
    if qtd_receive_cards > 0:
        ItemOrcamento.objects.create(
            orcamento=orcamento,
            tipo='receive_card',
            descricao=f"Receive Card ({qtd_receive_cards} unidades)",
            quantidade=qtd_receive_cards,
            unidade='un',
            preco_unit=0
        )
    
    # Kit sobressalente (sempre incluso)
    ItemOrcamento.objects.create(
        orcamento=orcamento,
        tipo='kit_sobressalente',
        descricao="Kit Sobressalente",
        quantidade=1,
        unidade='un',
        preco_unit=0
    )
    
    # Treinamento e instalação (sempre incluso)
    ItemOrcamento.objects.create(
        orcamento=orcamento,
        tipo='treinamento_instalacao',
        descricao="Treinamento e Instalação",
        quantidade=1,
        unidade='un',
        preco_unit=0
    )
    
    # Frete e despesas técnicas
    if form_data.get('distancia_km_ida') and form_data.get('horas_viagem_ida'):
        valor_frete = calcular_frete_despesas(
            form_data['distancia_km_ida'],
            form_data['horas_viagem_ida']
        )
        
        ItemOrcamento.objects.create(
            orcamento=orcamento,
            tipo='frete_despesas',
            descricao="Frete e Despesas Técnicas",
            quantidade=1,
            unidade='un',
            preco_unit=valor_frete
        )
    
    # Estrutura metálica
    if form_data.get('incluir_estrutura'):
        # Aqui você pode adicionar um valor padrão ou permitir que o usuário defina
        ItemOrcamento.objects.create(
            orcamento=orcamento,
            tipo='estrutura',
            descricao="Estrutura Metálica",
            quantidade=1,
            unidade='un',
            preco_unit=0  # Valor padrão, deve ser ajustado
        )
    
    # Garantia extra
    if form_data.get('incluir_garantia_extra'):
        ItemOrcamento.objects.create(
            orcamento=orcamento,
            tipo='garantia_extra',
            descricao="Garantia Extra",
            quantidade=1,
            unidade='un',
            preco_unit=0  # Valor padrão, deve ser ajustado
        )


@login_required
def orcamento_detalhe(request, pk):
    """Visualização detalhada do orçamento"""
    orcamento = get_object_or_404(Orcamento, pk=pk)
    itens = orcamento.itens.all()
    
    context = {
        'orcamento': orcamento,
        'itens': itens,
        'totais': calcular_totais_com_desconto(orcamento),
    }
    
    return render(request, 'orcamentos/orcamento_detalhe.html', context)


@login_required
def orcamento_pdf(request, pk):
    """Gera e baixa PDF do orçamento"""
    orcamento = get_object_or_404(Orcamento, pk=pk)
    
    try:
        pdf_content = gerar_pdf_orcamento(orcamento)
        
        response = HttpResponse(pdf_content, content_type='application/pdf')
        filename = f"Proposta LED Expert - {orcamento.cliente_nome}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response
        
    except Exception as e:
        messages.error(request, f'Erro ao gerar PDF: {str(e)}')
        return redirect('orcamentos:orcamento_detalhe', pk=pk)


@login_required
def orcamento_lista(request):
    """Lista de orçamentos"""
    orcamentos = Orcamento.objects.all().order_by('-data', '-criado_em')
    
    # Filtros
    search = request.GET.get('search')
    vendedor_id = request.GET.get('vendedor')
    
    if search:
        orcamentos = orcamentos.filter(
            models.Q(numero__icontains=search) |
            models.Q(cliente_nome__icontains=search)
        )
    
    if vendedor_id:
        orcamentos = orcamentos.filter(vendedor_id=vendedor_id)
    
    paginator = Paginator(orcamentos, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'vendedores': Vendedor.objects.all(),
        'search': search,
        'vendedor_id': vendedor_id,
    }
    
    return render(request, 'orcamentos/orcamento_lista.html', context)


@require_http_methods(["POST"])
@login_required
def calcular_item_personalizado(request):
    """Calcula valores para item personalizado via AJAX"""
    painel_id = request.POST.get('painel_id')
    largura_m = request.POST.get('largura_m')
    altura_m = request.POST.get('altura_m')
    
    try:
        painel = Painel.objects.get(pk=painel_id)
        largura = parse_medida_ptbr(largura_m)
        altura = parse_medida_ptbr(altura_m)
        
        area_m2, preco_m2, valor_total = calcular_personalizado_m2(painel, largura, altura)
        qtd_receive_cards = calcular_receive_cards(painel, largura, altura)
        
        return JsonResponse({
            'success': True,
            'area_m2': formatar_medida_br(area_m2),
            'preco_m2': formatar_moeda_br(preco_m2),
            'valor_total': formatar_moeda_br(valor_total),
            'qtd_receive_cards': qtd_receive_cards
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })


@require_http_methods(["POST"])
@login_required
def calcular_frete_ajax(request):
    """Calcula frete via AJAX"""
    distancia_km_ida = request.POST.get('distancia_km_ida')
    horas_viagem_ida = request.POST.get('horas_viagem_ida')
    
    try:
        distancia = parse_medida_ptbr(distancia_km_ida)
        horas = parse_medida_ptbr(horas_viagem_ida)
        
        valor_total = calcular_frete_despesas(distancia, horas)
        
        return JsonResponse({
            'success': True,
            'valor_total': formatar_moeda_br(valor_total)
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })


def calcular_totais_com_desconto(orcamento):
    """Calcula totais com desconto para exibição"""
    return {
        'total_base_desconto': orcamento.total_base_desconto,
        'valor_desconto': orcamento.valor_desconto,
        'total_geral_prazo': orcamento.total_geral_prazo,
        'total_geral_vista': orcamento.total_geral_vista,
        'tem_desconto': orcamento.valor_desconto > 0
    }


# Importações necessárias que faltavam
from django.db import models
from core.utils import parse_medida_ptbr, formatar_moeda_br, formatar_medida_br