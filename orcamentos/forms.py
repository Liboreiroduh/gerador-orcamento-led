from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Orcamento, ItemOrcamento
from core.models import Vendedor, Painel, Controladora
from core.utils import (
    parse_decimal_ptbr, parse_medida_ptbr, validar_moeda_ptbr,
    calcular_receive_cards, calcular_personalizado_m2, calcular_frete_despesas
)


class OrcamentoForm(forms.ModelForm):
    class Meta:
        model = Orcamento
        fields = [
            'cliente_nome', 'vendedor', 'desconto_percent', 
            'distancia_km_ida', 'horas_viagem_ida'
        ]
        widgets = {
            'cliente_nome': forms.TextInput(attrs={'class': 'form-control'}),
            'vendedor': forms.Select(attrs={'class': 'form-control'}),
            'desconto_percent': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'distancia_km_ida': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'horas_viagem_ida': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['vendedor'].queryset = Vendedor.objects.all()
        self.fields['vendedor'].empty_label = "Selecione um vendedor"


class ItemCatalogoForm(forms.Form):
    painel = forms.ModelChoiceField(
        queryset=Painel.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Selecione um painel"
    )
    quantidade = forms.DecimalField(
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'step': '1'}),
        min_value=1,
        decimal_places=0
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['painel'].label = "Painel"
        self.fields['quantidade'].label = "Quantidade (un)"


class ItemPersonalizadoForm(forms.Form):
    painel = forms.ModelChoiceField(
        queryset=Painel.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Selecione um painel"
    )
    largura_m = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 2,50'}),
        max_length=10
    )
    altura_m = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 1,50'}),
        max_length=10
    )
    
    def clean_largura_m(self):
        valor = self.cleaned_data.get('largura_m')
        try:
            return parse_medida_ptbr(valor)
        except ValidationError:
            raise ValidationError("Valor de largura inválido")
    
    def clean_altura_m(self):
        valor = self.cleaned_data.get('altura_m')
        try:
            return parse_medida_ptbr(valor)
        except ValidationError:
            raise ValidationError("Valor de altura inválido")
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['painel'].label = "Painel"
        self.fields['largura_m'].label = "Largura (m)"
        self.fields['altura_m'].label = "Altura (m)"


class ItemControladoraForm(forms.Form):
    controladora = forms.ModelChoiceField(
        queryset=Controladora.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Selecione uma controladora"
    )
    quantidade = forms.DecimalField(
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'step': '1'}),
        min_value=1,
        decimal_places=0,
        initial=1
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['controladora'].label = "Controladora"
        self.fields['quantidade'].label = "Quantidade (un)"


class ItemEstruturaForm(forms.Form):
    preco_unit = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 1.000,00'}),
        max_length=20
    )
    
    def clean_preco_unit(self):
        valor = self.cleaned_data.get('preco_unit')
        if not valor or valor.strip() == '':
            return None
        
        if not validar_moeda_ptbr(valor):
            raise ValidationError("Use vírgula como separador decimal, ex.: 1.000,00")
        
        try:
            return parse_decimal_ptbr(valor)
        except ValidationError:
            raise ValidationError("Valor monetário inválido")
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['preco_unit'].label = "Preço Unitário"


class ItemGarantiaForm(forms.Form):
    anos = forms.IntegerField(
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'max': '10'}),
        min_value=1,
        max_value=10
    )
    preco_unit = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 500,00'}),
        max_length=20
    )
    
    def clean_preco_unit(self):
        valor = self.cleaned_data.get('preco_unit')
        if not valor or valor.strip() == '':
            return None
        
        if not validar_moeda_ptbr(valor):
            raise ValidationError("Use vírgula como separador decimal, ex.: 500,00")
        
        try:
            return parse_decimal_ptbr(valor)
        except ValidationError:
            raise ValidationError("Valor monetário inválido")
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['anos'].label = "Anos de garantia"
        self.fields['preco_unit'].label = "Preço Unitário"


class OrcamentoWizardForm(forms.Form):
    """
    Formulário principal para o wizard de criação de orçamento
    """
    # Etapa 1: Informações básicas
    cliente_nome = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    vendedor = forms.ModelChoiceField(
        queryset=Vendedor.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Selecione um vendedor"
    )
    desconto_percent = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 10,00'})
    )
    
    # Etapa 2: Itens do orçamento (serão tratados separadamente)
    
    # Etapa 3: Informações de frete
    distancia_km_ida = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 100,50'})
    )
    horas_viagem_ida = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 2,50'})
    )
    
    # Opções
    incluir_estrutura = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    incluir_garantia_extra = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    def clean_desconto_percent(self):
        valor = self.cleaned_data.get('desconto_percent')
        if not valor or valor.strip() == '':
            return None
        
        if not validar_moeda_ptbr(valor):
            raise ValidationError("Use vírgula como separador decimal, ex.: 10,00")
        
        try:
            return parse_decimal_ptbr(valor)
        except ValidationError:
            raise ValidationError("Valor de desconto inválido")
    
    def clean_distancia_km_ida(self):
        valor = self.cleaned_data.get('distancia_km_ida')
        if not valor or valor.strip() == '':
            return None
        
        try:
            return parse_medida_ptbr(valor)
        except ValidationError:
            raise ValidationError("Valor de distância inválido")
    
    def clean_horas_viagem_ida(self):
        valor = self.cleaned_data.get('horas_viagem_ida')
        if not valor or valor.strip() == '':
            return None
        
        try:
            return parse_medida_ptbr(valor)
        except ValidationError:
            raise ValidationError("Valor de horas inválido")
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['cliente_nome'].label = "Nome do Cliente"
        self.fields['vendedor'].label = "Vendedor"
        self.fields['desconto_percent'].label = "Desconto (%)"
        self.fields['distancia_km_ida'].label = "Distância (km ida)"
        self.fields['horas_viagem_ida'].label = "Horas de viagem (ida)"
        self.fields['incluir_estrutura'].label = "Incluir estrutura metálica"
        self.fields['incluir_garantia_extra'].label = "Incluir garantia extra"