from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from core.models import Painel, Controladora
from django.db.models import Q


def catalogo_lista(request):
    """View principal do catálogo com filtros"""
    
    # Filtros
    tipo = request.GET.get('tipo', '')
    pixel_pitch = request.GET.get('pixel_pitch', '')
    linha = request.GET.get('linha', '')
    search = request.GET.get('search', '')
    
    # Filtra painéis
    paineis = Painel.objects.all()
    
    if tipo:
        paineis = paineis.filter(tipo=tipo)
    
    if pixel_pitch:
        paineis = paineis.filter(pixel_pitch__icontains=pixel_pitch)
    
    if linha:
        paineis = paineis.filter(linha=linha)
    
    if search:
        paineis = paineis.filter(
            Q(modelo__icontains=search) |
            Q(pixel_pitch__icontains=search)
        )
    
    # Filtra controladoras
    controladoras = Controladora.objects.all()
    
    if search:
        controladoras = controladoras.filter(
            Q(modelo__icontains=search) |
            Q(ficha_tecnica__icontains=search)
        )
    
    # Paginação
    paineis_paginator = Paginator(paineis, 12)
    controladoras_paginator = Paginator(controladoras, 12)
    
    page_number = request.GET.get('page')
    paineis_page = paineis_paginator.get_page(page_number)
    controladoras_page = controladoras_paginator.get_page(page_number)
    
    context = {
        'paineis': paineis_page,
        'controladoras': controladoras_page,
        'filtros': {
            'tipo': tipo,
            'pixel_pitch': pixel_pitch,
            'linha': linha,
            'search': search,
        },
        'tipos_painel': Painel.TIPO_CHOICES,
        'linhas_painel': Painel.LINHA_CHOICES,
        'pixel_pitches': Painel.objects.values_list('pixel_pitch', flat=True).distinct(),
    }
    
    return render(request, 'catalogo/catalogo_lista.html', context)


def painel_detalhe(request, pk):
    """Detalhe de um painel específico"""
    painel = get_object_or_404(Painel, pk=pk)
    
    context = {
        'painel': painel,
    }
    
    return render(request, 'catalogo/painel_detalhe.html', context)


def controladora_detalhe(request, pk):
    """Detalhe de uma controladora específica"""
    controladora = get_object_or_404(Controladora, pk=pk)
    
    context = {
        'controladora': controladora,
    }
    
    return render(request, 'catalogo/controladora_detalhe.html', context)