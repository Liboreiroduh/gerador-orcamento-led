from decimal import Decimal, InvalidOperation
import math
from django.core.exceptions import ValidationError


def formatar_moeda_br(valor):
    """
    Formata valor monetário em PT-BR
    Ex: 1000000.00 -> R$ 1.000.000,00
    """
    if valor is None:
        return "R$ 0,00"
    
    try:
        valor_decimal = float(valor)
        return f"R$ {valor_decimal:,.2f}".replace('.', 'X').replace(',', '.').replace('X', ',')
    except (ValueError, TypeError):
        return "R$ 0,00"


def parse_decimal_ptbr(valor_str):
    """
    Converte string PT-BR para Decimal
    Valida e rejeita se usar ponto como separador decimal
    """
    if not valor_str or valor_str.strip() == '':
        return Decimal('0.00')
    
    valor_str = valor_str.strip()
    
    # Verifica se usa ponto como separador decimal (inválido)
    if '.' in valor_str and ',' not in valor_str:
        raise ValidationError("Use vírgula como separador decimal, ex.: 52,16")
    
    # Remove pontos de milhar e substitui vírgula por ponto
    valor_limpo = valor_str.replace('.', '').replace(',', '.')
    
    try:
        return Decimal(valor_limpo)
    except (InvalidOperation, ValueError):
        raise ValidationError("Valor monetário inválido")


def parse_medida_ptbr(valor_str):
    """
    Converte string de medida (aceita vírgula ou ponto) para Decimal
    """
    if not valor_str or valor_str.strip() == '':
        return Decimal('0.00')
    
    valor_str = valor_str.strip()
    
    # Remove pontos de milhar e substitui vírgula por ponto
    valor_limpo = valor_str.replace('.', '').replace(',', '.')
    
    try:
        return Decimal(valor_limpo)
    except (InvalidOperation, ValueError):
        raise ValidationError("Valor de medida inválido")


def formatar_medida_br(valor, casas_decimais=2):
    """
    Formata medida em PT-BR
    Ex: 1.92 -> 1,92
    """
    if valor is None:
        return f"0,{casas_decimais * '0'}"
    
    try:
        valor_decimal = float(valor)
        return f"{valor_decimal:.{casas_decimais}f}".replace('.', ',')
    except (ValueError, TypeError):
        return f"0,{casas_decimais * '0'}"


def calcular_receive_cards(painel, largura_m, altura_m, quantidade_gabinetes=None):
    """
    Calcula quantidade de receive cards necessários
    
    Args:
        painel: Objeto Painel
        largura_m: Largura em metros (para painel personalizado)
        altura_m: Altura em metros (para painel personalizado)
        quantidade_gabinetes: Quantidade de gabinetes (para painel catálogo)
    
    Returns:
        int: Quantidade de receive cards
    """
    if quantidade_gabinetes is not None:
        # Painel catálogo: quantidade = número de gabinetes
        return int(quantidade_gabinetes)
    elif largura_m and altura_m and painel:
        # Painel personalizado: cálculo baseado nas dimensões
        largura_painel_m = painel.largura_mm / 1000
        altura_painel_m = painel.altura_mm / 1000
        
        qtd_largura = math.ceil(largura_m / largura_painel_m)
        qtd_altura = math.ceil(altura_m / altura_painel_m)
        
        return qtd_largura * qtd_altura
    
    return 0


def calcular_personalizado_m2(painel, largura_m, altura_m):
    """
    Calcula valor total para painel personalizado por m²
    
    Args:
        painel: Objeto Painel
        largura_m: Largura em metros
        altura_m: Altura em metros
    
    Returns:
        tuple: (area_m2, preco_m2, valor_total)
    """
    if not painel or not largura_m or not altura_m:
        return Decimal('0.00'), Decimal('0.00'), Decimal('0.00')
    
    # Calcula área total
    area_m2 = largura_m * altura_m
    
    # Calcula preço por m² do painel
    area_painel_m2 = (painel.largura_mm * painel.altura_mm) / 1000000
    preco_m2 = painel.preco_gabinete / area_painel_m2
    
    # Calcula valor total
    valor_total = area_m2 * preco_m2
    
    return area_m2, preco_m2, valor_total


def calcular_frete_despesas(distancia_km_ida, horas_viagem_ida):
    """
    Calcula valor de frete e despesas técnicas
    
    Args:
        distancia_km_ida: Distância em km (ida)
        horas_viagem_ida: Horas de viagem (ida)
    
    Returns:
        Decimal: Valor total do frete e despesas
    """
    if not distancia_km_ida or not horas_viagem_ida:
        return Decimal('0.00')
    
    # Combustível: ((distancia_km_ida / 7) * 6) * 2
    combustivel = ((distancia_km_ida / Decimal('7')) * Decimal('6')) * Decimal('2')
    
    # Diárias: dias = ceil(((horas_viagem_ida * 2) + 16) / 8); custo_diarias = dias * 500
    horas_total = (horas_viagem_ida * Decimal('2')) + Decimal('16')
    dias = math.ceil(float(horas_total) / 8)
    custo_diarias = Decimal(str(dias)) * Decimal('500')
    
    # Total
    total = combustivel + custo_diarias
    
    return total


def calcular_totais_com_desconto(orcamento):
    """
    Calcula totais com e sem desconto
    
    Args:
        orcamento: Objeto Orcamento
    
    Returns:
        dict: Dicionário com os totais calculados
    """
    # Total base para desconto (gabinetes + controladoras)
    total_base_desconto = orcamento.total_base_desconto
    
    # Valor do desconto
    valor_desconto = orcamento.valor_desconto
    
    # Total geral sem desconto
    total_geral_prazo = orcamento.total_geral_prazo
    
    # Total geral com desconto
    total_geral_vista = orcamento.total_geral_vista
    
    return {
        'total_base_desconto': total_base_desconto,
        'valor_desconto': valor_desconto,
        'total_geral_prazo': total_geral_prazo,
        'total_geral_vista': total_geral_vista,
        'tem_desconto': valor_desconto > 0
    }


def validar_moeda_ptbr(valor_str):
    """
    Valida se a string está no formato PT-BR correto
    Retorna True se válido, False se inválido
    """
    if not valor_str or valor_str.strip() == '':
        return True
    
    valor_str = valor_str.strip()
    
    # Verifica se usa ponto como separador decimal (inválido)
    if '.' in valor_str and ',' not in valor_str:
        return False
    
    # Verifica se tem apenas uma vírgula
    if valor_str.count(',') > 1:
        return False
    
    # Verifica se só contém dígitos, vírgula e ponto (para milhares)
    partes = valor_str.replace('.', '').split(',')
    if len(partes) > 2:
        return False
    
    # Verifica se as partes são numéricas
    for parte in partes:
        if parte and not parte.isdigit():
            return False
    
    return True


def get_tipo_item_display(tipo):
    """
    Retorna descrição amigável do tipo de item
    """
    tipos = {
        'gabinete_catalogo': 'Gabinete Catálogo',
        'gabinete_personalizado': 'Gabinete Personalizado',
        'controladora': 'Controladora',
        'frete_despesas': 'Frete e Despesas Técnicas',
        'estrutura': 'Estrutura',
        'garantia_extra': 'Garantia Extra',
        'kit_sobressalente': 'Kit Sobressalente',
        'treinamento_instalacao': 'Treinamento e Instalação',
        'receive_card': 'Receive Card',
    }
    
    return tipos.get(tipo, tipo)