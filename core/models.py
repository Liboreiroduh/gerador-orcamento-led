from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
import math
from django.db import transaction


class Vendedor(models.Model):
    nome = models.CharField(max_length=100, unique=True, verbose_name="Nome")
    
    class Meta:
        verbose_name = "Vendedor"
        verbose_name_plural = "Vendedores"
        ordering = ['nome']
    
    def __str__(self):
        return self.nome


class Painel(models.Model):
    TIPO_CHOICES = [
        ('indoor', 'Indoor'),
        ('outdoor', 'Outdoor'),
    ]
    
    LINHA_CHOICES = [
        ('Rental', 'Rental'),
        ('Fixa', 'Fixa'),
        ('Outros', 'Outros'),
    ]
    
    modelo = models.CharField(max_length=100, verbose_name="Modelo")
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES, verbose_name="Tipo")
    pixel_pitch = models.CharField(max_length=10, verbose_name="Pixel Pitch")
    largura_mm = models.IntegerField(verbose_name="Largura (mm)")
    altura_mm = models.IntegerField(verbose_name="Altura (mm)")
    preco_gabinete = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="Preço do Gabinete"
    )
    linha = models.CharField(
        max_length=20, 
        choices=LINHA_CHOICES, 
        blank=True, 
        null=True, 
        verbose_name="Linha"
    )
    
    class Meta:
        verbose_name = "Painel"
        verbose_name_plural = "Painéis"
        ordering = ['modelo']
    
    def __str__(self):
        return f"{self.modelo} ({self.tipo}) {self.pixel_pitch}"
    
    @property
    def area_m2(self):
        """Calcula a área em m² do painel"""
        return (self.largura_mm * self.altura_mm) / 1000000
    
    @property
    def preco_m2(self):
        """Calcula o preço por m² do painel"""
        if self.area_m2 > 0:
            return self.preco_gabinete / self.area_m2
        return Decimal('0.00')


class Controladora(models.Model):
    modelo = models.CharField(max_length=100, verbose_name="Modelo")
    preco = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Preço")
    ficha_tecnica = models.TextField(
        blank=True, 
        null=True, 
        verbose_name="Ficha Técnica"
    )
    
    class Meta:
        verbose_name = "Controladora"
        verbose_name_plural = "Controladoras"
        ordering = ['modelo']
    
    def __str__(self):
        return self.modelo


class SequenciaAnual(models.Model):
    ano = models.IntegerField(unique=True, verbose_name="Ano")
    atual = models.IntegerField(verbose_name="Sequência Atual")
    
    class Meta:
        verbose_name = "Sequência Anual"
        verbose_name_plural = "Sequências Anuais"
    
    def __str__(self):
        return f"{self.ano}: {self.atual}"
    
    @classmethod
    @transaction.atomic
    def proximo_numero(cls):
        """Gera o próximo número de orçamento no formato AAAA + sequencia + MM"""
        from django.utils import timezone
        
        ano_atual = timezone.now().year
        mes_atual = timezone.now().month
        
        # Obtém ou cria a sequência para o ano atual
        sequencia, created = cls.objects.select_for_update().get_or_create(
            ano=ano_atual,
            defaults={'atual': 0}
        )
        
        # Incrementa a sequência
        sequencia.atual += 1
        sequencia.save()
        
        # Formata o número: AAAA + sequencia(0001) + MM
        return f"{ano_atual} {sequencia.atual:04d} {mes_atual:02d}"


class Orcamento(models.Model):
    numero = models.CharField(
        max_length=20, 
        unique=True, 
        verbose_name="Número do Orçamento"
    )
    cliente_nome = models.CharField(max_length=200, verbose_name="Nome do Cliente")
    vendedor = models.ForeignKey(
        Vendedor, 
        on_delete=models.PROTECT, 
        verbose_name="Vendedor"
    )
    data = models.DateField(auto_now_add=True, verbose_name="Data")
    desconto_percent = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        blank=True, 
        null=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name="Desconto (%)"
    )
    dolar_referencia = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=Decimal('6.00'),
        verbose_name="Dólar Referência"
    )
    criado_por = models.ForeignKey(
        User, 
        on_delete=models.PROTECT, 
        verbose_name="Criado por"
    )
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    atualizado_em = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")
    
    # Campos para cálculo de frete
    distancia_km_ida = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        blank=True, 
        null=True,
        verbose_name="Distância (km ida)"
    )
    horas_viagem_ida = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        blank=True, 
        null=True,
        verbose_name="Horas de viagem (ida)"
    )
    
    class Meta:
        verbose_name = "Orçamento"
        verbose_name_plural = "Orçamentos"
        ordering = ['-data', '-criado_em']
    
    def __str__(self):
        return f"Orçamento {self.numero} - {self.cliente_nome}"
    
    def save(self, *args, **kwargs):
        """Gera automaticamente o número do orçamento se não existir"""
        if not self.numero:
            self.numero = SequenciaAnual.proximo_numero()
        super().save(*args, **kwargs)
    
    @property
    def total_gabinetes(self):
        """Calcula o total dos gabinetes"""
        itens_gabinetes = self.itens.filter(
            tipo__in=['gabinete_catalogo', 'gabinete_personalizado']
        )
        return sum(item.subtotal for item in itens_gabinetes)
    
    @property
    def total_controladoras(self):
        """Calcula o total das controladoras"""
        itens_controladoras = self.itens.filter(tipo='controladora')
        return sum(item.subtotal for item in itens_controladoras)
    
    @property
    def total_base_desconto(self):
        """Total base para cálculo de desconto (gabinetes + controladoras)"""
        return self.total_gabinetes + self.total_controladoras
    
    @property
    def valor_desconto(self):
        """Calcula o valor do desconto"""
        if self.desconto_percent and self.desconto_percent > 0:
            return (self.total_base_desconto * self.desconto_percent) / 100
        return Decimal('0.00')
    
    @property
    def total_geral_prazo(self):
        """Total geral sem desconto"""
        return sum(item.subtotal for item in self.itens.all())
    
    @property
    def total_geral_vista(self):
        """Total geral com desconto aplicado apenas a gabinetes + controladoras"""
        total_demais_itens = self.total_geral_prazo - self.total_base_desconto
        total_base_com_desconto = self.total_base_desconto - self.valor_desconto
        return total_base_com_desconto + total_demais_itens


class ItemOrcamento(models.Model):
    TIPO_CHOICES = [
        ('gabinete_catalogo', 'Gabinete Catálogo'),
        ('gabinete_personalizado', 'Gabinete Personalizado'),
        ('controladora', 'Controladora'),
        ('frete_despesas', 'Frete e Despesas Técnicas'),
        ('estrutura', 'Estrutura'),
        ('garantia_extra', 'Garantia Extra'),
        ('kit_sobressalente', 'Kit Sobressalente'),
        ('treinamento_instalacao', 'Treinamento e Instalação'),
        ('receive_card', 'Receive Card'),
    ]
    
    UNIDADE_CHOICES = [
        ('un', 'Unidade'),
        ('m²', 'Metro Quadrado'),
    ]
    
    orcamento = models.ForeignKey(
        Orcamento, 
        on_delete=models.CASCADE, 
        related_name='itens',
        verbose_name="Orçamento"
    )
    tipo = models.CharField(max_length=25, choices=TIPO_CHOICES, verbose_name="Tipo")
    descricao = models.CharField(max_length=200, verbose_name="Descrição")
    quantidade = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="Quantidade"
    )
    unidade = models.CharField(
        max_length=3, 
        choices=UNIDADE_CHOICES, 
        default='un',
        verbose_name="Unidade"
    )
    preco_unit = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name="Preço Unitário"
    )
    subtotal = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        verbose_name="Subtotal"
    )
    
    # Campos específicos para gabinete catálogo
    painel = models.ForeignKey(
        Painel, 
        on_delete=models.PROTECT, 
        blank=True, 
        null=True,
        verbose_name="Painel"
    )
    
    # Campos específicos para gabinete personalizado
    largura_m = models.DecimalField(
        max_digits=6, 
        decimal_places=3, 
        blank=True, 
        null=True,
        verbose_name="Largura (m)"
    )
    altura_m = models.DecimalField(
        max_digits=6, 
        decimal_places=3, 
        blank=True, 
        null=True,
        verbose_name="Altura (m)"
    )
    area_m2 = models.DecimalField(
        max_digits=8, 
        decimal_places=3, 
        blank=True, 
        null=True,
        verbose_name="Área (m²)"
    )
    
    class Meta:
        verbose_name = "Item do Orçamento"
        verbose_name_plural = "Itens do Orçamento"
        ordering = ['id']
    
    def __str__(self):
        return f"{self.descricao} - {self.quantidade} {self.unidade}"
    
    def save(self, *args, **kwargs):
        """Calcula automaticamente o subtotal"""
        if self.tipo == 'gabinete_personalizado' and self.painel:
            # Calcula preço por m² e total personalizado
            preco_m2 = self.painel.preco_m2
            area = self.largura_m * self.altura_m
            self.preco_unit = preco_m2
            self.subtotal = area * preco_m2
            self.area_m2 = area
        elif self.tipo in ['kit_sobressalente', 'treinamento_instalacao', 'receive_card']:
            # Itens inclusos
            self.preco_unit = Decimal('0.00')
            self.subtotal = Decimal('0.00')
            self.descricao = self.descricao.replace('Incluso', '').strip() + ' (Incluso)'
        else:
            # Cálculo normal
            self.subtotal = self.quantidade * self.preco_unit
        
        super().save(*args, **kwargs)
    
    @property
    def is_incluso(self):
        """Verifica se o item é do tipo 'Incluso'"""
        return self.tipo in ['kit_sobressalente', 'treinamento_instalacao', 'receive_card']
    
    @property
    def preco_unit_display(self):
        """Retorna o preço unitário formatado para exibição"""
        if self.is_incluso:
            return "Incluso"
        return self.preco_unit
    
    @property
    def subtotal_display(self):
        """Retorna o subtotal formatado para exibição"""
        if self.is_incluso:
            return "Incluso"
        return self.subtotal