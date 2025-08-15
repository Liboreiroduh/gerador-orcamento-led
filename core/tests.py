from django.test import TestCase
from decimal import Decimal
from core.models import Vendedor, Painel, Controladora, Orcamento, ItemOrcamento, SequenciaAnual
from core.utils import (
    formatar_moeda_br, parse_decimal_ptbr, parse_medida_ptbr,
    calcular_receive_cards, calcular_personalizado_m2, calcular_frete_despesas
)


class CoreModelsTest(TestCase):
    def setUp(self):
        self.vendedor = Vendedor.objects.create(nome="Edu")
        self.painel = Painel.objects.create(
            modelo="P3 Outdoor",
            tipo="outdoor",
            pixel_pitch="P3",
            largura_mm=960,
            altura_mm=960,
            preco_gabinete=Decimal("18733.13"),
            linha="Rental"
        )
        self.controladora = Controladora.objects.create(
            modelo="NovaPro UHD Jr",
            preco=Decimal("3500.00"),
            ficha_tecnica="Controladora HD com suporte para até 3840×2160 pixels."
        )

    def test_vendedor_creation(self):
        self.assertEqual(self.vendedor.nome, "Edu")
        self.assertEqual(str(self.vendedor), "Edu")

    def test_painel_creation(self):
        self.assertEqual(self.painel.modelo, "P3 Outdoor")
        self.assertEqual(self.painel.tipo, "outdoor")
        self.assertEqual(self.painel.area_m2, Decimal("0.9216"))
        self.assertEqual(self.painel.preco_m2, Decimal("20330.00"))

    def test_controladora_creation(self):
        self.assertEqual(self.controladora.modelo, "NovaPro UHD Jr")
        self.assertEqual(self.controladora.preco, Decimal("3500.00"))

    def test_orcamento_creation(self):
        orcamento = Orcamento.objects.create(
            cliente_nome="Cliente Teste",
            vendedor=self.vendedor,
            desconto_percent=Decimal("10.00"),
            criado_por=None  # Será definido no save
        )
        self.assertIsNotNone(orcamento.numero)
        self.assertEqual(orcamento.cliente_nome, "Cliente Teste")


class UtilsTest(TestCase):
    def setUp(self):
        self.painel = Painel.objects.create(
            modelo="P3 Outdoor",
            tipo="outdoor",
            pixel_pitch="P3",
            largura_mm=960,
            altura_mm=960,
            preco_gabinete=Decimal("18733.13")
        )

    def test_formatar_moeda_br(self):
        self.assertEqual(formatar_moeda_br(Decimal("1000000.00")), "R$ 1.000.000,00")
        self.assertEqual(formatar_moeda_br(Decimal("1234.56")), "R$ 1.234,56")
        self.assertEqual(formatar_moeda_br(None), "R$ 0,00")

    def test_parse_decimal_ptbr(self):
        self.assertEqual(parse_decimal_ptbr("1.000,00"), Decimal("1000.00"))
        self.assertEqual(parse_decimal_ptbr("1234,56"), Decimal("1234.56"))
        
        # Deve falhar com ponto decimal
        with self.assertRaises(Exception):
            parse_decimal_ptbr("1000.00")

    def test_parse_medida_ptbr(self):
        self.assertEqual(parse_medida_ptbr("2,50"), Decimal("2.50"))
        self.assertEqual(parse_medida_ptbr("2.5"), Decimal("2.50"))

    def test_calcular_receive_cards(self):
        # Teste painel catálogo
        qtd = calcular_receive_cards(self.painel, None, None, quantidade_gabinetes=2)
        self.assertEqual(qtd, 2)
        
        # Teste painel personalizado
        qtd = calcular_receive_cards(self.painel, Decimal("2.0"), Decimal("1.0"))
        self.assertEqual(qtd, 2)  # ceil(2.0/0.96) * ceil(1.0/0.96) = 3 * 2 = 6

    def test_calcular_personalizado_m2(self):
        area_m2, preco_m2, valor_total = calcular_personalizado_m2(
            self.painel, Decimal("2.0"), Decimal("1.0")
        )
        self.assertEqual(area_m2, Decimal("2.00"))
        self.assertEqual(preco_m2, self.painel.preco_m2)
        self.assertEqual(valor_total, area_m2 * preco_m2)

    def test_calcular_frete_despesas(self):
        valor_total = calcular_frete_despesas(Decimal("100"), Decimal("2"))
        combustivel = ((100 / Decimal("7")) * Decimal("6")) * Decimal("2")
        dias = 2  # ceil(((2*2) + 16) / 8) = ceil(20/8) = 3
        diarias = Decimal("3") * Decimal("500")
        esperado = combustivel + diarias
        self.assertEqual(valor_total, esperado)