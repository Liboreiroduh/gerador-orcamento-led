from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.http import HttpResponse
from .models import Vendedor, Painel, Controladora, Orcamento, ItemOrcamento, SequenciaAnual
import os
from django.conf import settings


@admin.register(Vendedor)
class VendedorAdmin(admin.ModelAdmin):
    list_display = ['nome']
    search_fields = ['nome']
    ordering = ['nome']


@admin.register(Painel)
class PainelAdmin(admin.ModelAdmin):
    list_display = ['modelo', 'tipo', 'pixel_pitch', 'largura_mm', 'altura_mm', 'preco_gabinete', 'linha']
    list_filter = ['tipo', 'linha']
    search_fields = ['modelo', 'pixel_pitch']
    ordering = ['modelo']


@admin.register(Controladora)
class ControladoraAdmin(admin.ModelAdmin):
    list_display = ['modelo', 'preco']
    search_fields = ['modelo']
    ordering = ['modelo']


class ItemOrcamentoInline(admin.TabularInline):
    model = ItemOrcamento
    extra = 0
    fields = [
        'tipo', 'descricao', 'quantidade', 'unidade', 'preco_unit', 
        'subtotal', 'painel', 'largura_m', 'altura_m', 'area_m2'
    ]
    readonly_fields = ['subtotal', 'area_m2']


@admin.register(Orcamento)
class OrcamentoAdmin(admin.ModelAdmin):
    list_display = [
        'numero', 'cliente_nome', 'vendedor', 'data', 'desconto_percent', 
        'total_geral_prazo', 'total_geral_vista', 'criado_por'
    ]
    list_filter = ['vendedor', 'data', 'desconto_percent']
    search_fields = ['numero', 'cliente_nome']
    readonly_fields = ['numero', 'data', 'criado_em', 'atualizado_em']
    inlines = [ItemOrcamentoInline]
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('numero', 'cliente_nome', 'vendedor', 'data', 'criado_por')
        }),
        ('Valores e Descontos', {
            'fields': ('desconto_percent', 'dolar_referencia')
        }),
        ('Cálculo de Frete', {
            'fields': ('distancia_km_ida', 'horas_viagem_ida')
        }),
        ('Datas', {
            'fields': ('criado_em', 'atualizado_em'),
            'classes': ('collapse',)
        }),
    )
    
    def total_geral_prazo(self, obj):
        return formatar_moeda_br(obj.total_geral_prazo)
    total_geral_prazo.short_description = 'Total à Prazo'
    
    def total_geral_vista(self, obj):
        return formatar_moeda_br(obj.total_geral_vista)
    total_geral_vista.short_description = 'Total à Vista'
    
    def save_model(self, request, obj, form, change):
        if not change:  # Se é um novo objeto
            obj.criado_por = request.user
        super().save_model(request, obj, form, change)
    
    def response_change(self, request, obj):
        if "_generate_pdf" in request.POST:
            return self.generate_pdf(request, obj)
        return super().response_change(request, obj)
    
    def response_add(self, request, obj, post_url_continue=None):
        if "_generate_pdf" in request.POST:
            return self.generate_pdf(request, obj)
        return super().response_add(request, obj, post_url_continue)
    
    def generate_pdf(self, request, obj):
        """Gera PDF do orçamento"""
        try:
            from orcamentos.utils import gerar_pdf_orcamento
            
            pdf_content = gerar_pdf_orcamento(obj)
            
            response = HttpResponse(pdf_content, content_type='application/pdf')
            filename = f"Proposta LED Expert - {obj.cliente_nome}.pdf"
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            
            return response
            
        except Exception as e:
            self.message_user(request, f"Erro ao gerar PDF: {str(e)}", level='error')
            return reverse('admin:core_orcamento_change', args=[obj.pk])
    
    actions = ['generate_pdf_action', 'duplicate_orcamento_action']
    
    def generate_pdf_action(self, request, queryset):
        """Ação em massa para gerar PDF"""
        if queryset.count() != 1:
            self.message_user(
                request, 
                "Selecione apenas um orçamento para gerar PDF.", 
                level='error'
            )
            return
        
        orcamento = queryset.first()
        return self.generate_pdf(request, orcamento)
    generate_pdf_action.short_description = "Gerar PDF"
    
    def duplicate_orcamento_action(self, request, queryset):
        """Duplica orçamento selecionado"""
        if queryset.count() != 1:
            self.message_user(
                request, 
                "Selecione apenas um orçamento para duplicar.", 
                level='error'
            )
            return
        
        orcamento_original = queryset.first()
        
        # Duplica o orçamento
        novo_orcamento = Orcamento.objects.create(
            cliente_nome=f"{orcamento_original.cliente_nome} (Cópia)",
            vendedor=orcamento_original.vendedor,
            desconto_percent=orcamento_original.desconto_percent,
            dolar_referencia=orcamento_original.dolar_referencia,
            distancia_km_ida=orcamento_original.distancia_km_ida,
            horas_viagem_ida=orcamento_original.horas_viagem_ida,
            criado_por=request.user
        )
        
        # Duplica os itens
        for item_original in orcamento_original.itens.all():
            ItemOrcamento.objects.create(
                orcamento=novo_orcamento,
                tipo=item_original.tipo,
                descricao=item_original.descricao,
                quantidade=item_original.quantidade,
                unidade=item_original.unidade,
                preco_unit=item_original.preco_unit,
                painel=item_original.painel,
                largura_m=item_original.largura_m,
                altura_m=item_original.altura_m
            )
        
        self.message_user(
            request, 
            f"Orçamento {novo_orcamento.numero} criado com sucesso!", 
            level='success'
        )
    duplicate_orcamento_action.short_description = "Duplicar orçamento"


@admin.register(ItemOrcamento)
class ItemOrcamentoAdmin(admin.ModelAdmin):
    list_display = [
        'orcamento', 'tipo', 'descricao', 'quantidade', 'unidade', 
        'preco_unit_display', 'subtotal_display'
    ]
    list_filter = ['tipo', 'unidade']
    search_fields = ['descricao', 'orcamento__numero', 'orcamento__cliente_nome']
    readonly_fields = ['subtotal', 'area_m2', 'preco_unit_display', 'subtotal_display']
    
    def preco_unit_display(self, obj):
        if obj.is_incluso:
            return "Incluso"
        return formatar_moeda_br(obj.preco_unit)
    preco_unit_display.short_description = 'Preço Unitário'
    
    def subtotal_display(self, obj):
        if obj.is_incluso:
            return "Incluso"
        return formatar_moeda_br(obj.subtotal)
    subtotal_display.short_description = 'Subtotal'


@admin.register(SequenciaAnual)
class SequenciaAnualAdmin(admin.ModelAdmin):
    list_display = ['ano', 'atual']
    ordering = ['-ano']


# Função utilitária para formatação de moeda
def formatar_moeda_br(valor):
    """Formata valor monetário em PT-BR"""
    if valor is None:
        return "R$ 0,00"
    
    try:
        valor_decimal = float(valor)
        return f"R$ {valor_decimal:,.2f}".replace('.', 'X').replace(',', '.').replace('X', ',')
    except (ValueError, TypeError):
        return "R$ 0,00"