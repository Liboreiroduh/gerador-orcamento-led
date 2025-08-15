from django.template.loader import get_template
from django.http import HttpResponse
from xhtml2pdf import pisa
from io import BytesIO
from decimal import Decimal
from core.utils import formatar_moeda_br, formatar_medida_br, get_tipo_item_display
import os
from django.conf import settings


def gerar_pdf_orcamento(orcamento):
    """
    Gera PDF do orçamento completo com todas as páginas
    """
    template = get_template('orcamentos/pdf/orcamento_completo.html')
    
    context = {
        'orcamento': orcamento,
        'itens': orcamento.itens.all(),
        'totais': calcular_totais_com_desconto(orcamento),
        'formatar_moeda_br': formatar_moeda_br,
        'formatar_medida_br': formatar_medida_br,
        'get_tipo_item_display': get_tipo_item_display,
    }
    
    html = template.render(context)
    
    # Cria o PDF
    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(html.encode('UTF-8')), result)
    
    if not pdf.err:
        return result.getvalue()
    
    raise Exception("Erro ao gerar PDF")


def render_to_pdf(template_src, context_dict):
    """
    Função utilitária para renderizar template para PDF
    """
    template = get_template(template_src)
    html = template.render(context_dict)
    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(html.encode('UTF-8')), result)
    
    if not pdf.err:
        return result.getvalue()
    
    return None


def calcular_totais_com_desconto(orcamento):
    """Calcula totais com desconto para exibição no PDF"""
    return {
        'total_base_desconto': orcamento.total_base_desconto,
        'valor_desconto': orcamento.valor_desconto,
        'total_geral_prazo': orcamento.total_geral_prazo,
        'total_geral_vista': orcamento.total_geral_vista,
        'tem_desconto': orcamento.valor_desconto > 0
    }


def get_paineis_orcamento(orcamento):
    """
    Retorna lista de painéis únicos no orçamento para fichas técnicas
    """
    paineis_ids = set()
    paineis = []
    
    for item in orcamento.itens.filter(tipo__in=['gabinete_catalogo', 'gabinete_personalizado']):
        if item.painel and item.painel.id not in paineis_ids:
            paineis_ids.add(item.painel.id)
            paineis.append(item.painel)
    
    return paineis


def get_controladoras_orcamento(orcamento):
    """
    Retorna lista de controladoras únicas no orçamento para fichas técnicas
    """
    controladoras_ids = set()
    controladoras = []
    
    for item in orcamento.itens.filter(tipo='controladora'):
        if item.painel and item.painel.id not in controladoras_ids:
            controladoras_ids.add(item.painel.id)
            controladoras.append(item.painel)
    
    return controladoras