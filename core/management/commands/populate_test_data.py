from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import Vendedor, Painel, Controladora, SequenciaAnual
from decimal import Decimal
from django.utils import timezone


class Command(BaseCommand):
    help = 'Popula o banco de dados com dados de teste'

    def handle(self, *args, **options):
        self.stdout.write('Criando dados de teste...')
        
        # Criar usuário admin se não existir
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@example.com',
                password='admin123'
            )
            self.stdout.write('Usuário admin criado (admin/admin123)')
        
        # Criar vendedor
        vendedor, created = Vendedor.objects.get_or_create(
            nome='Edu',
            defaults={}
        )
        if created:
            self.stdout.write('Vendedor "Edu" criado')
        
        # Criar painéis de exemplo
        paineis_data = [
            {
                'modelo': 'P3 Outdoor',
                'tipo': 'outdoor',
                'pixel_pitch': 'P3',
                'largura_mm': 960,
                'altura_mm': 960,
                'preco_gabinete': Decimal('18733.13'),
                'linha': 'Rental'
            },
            {
                'modelo': 'P5 Indoor',
                'tipo': 'indoor',
                'pixel_pitch': 'P5',
                'largura_mm': 960,
                'altura_mm': 960,
                'preco_gabinete': Decimal('7990.00'),
                'linha': 'Fixa'
            },
            {
                'modelo': 'P4 Outdoor',
                'tipo': 'outdoor',
                'pixel_pitch': 'P4',
                'largura_mm': 1280,
                'altura_mm': 768,
                'preco_gabinete': Decimal('15200.00'),
                'linha': 'Rental'
            },
            {
                'modelo': 'P6 Indoor',
                'tipo': 'indoor',
                'pixel_pitch': 'P6',
                'largura_mm': 1920,
                'altura_mm': 1080,
                'preco_gabinete': Decimal('23500.00'),
                'linha': 'Fixa'
            },
            {
                'modelo': 'P2.5 Indoor',
                'tipo': 'indoor',
                'pixel_pitch': 'P2.5',
                'largura_mm': 640,
                'altura_mm': 480,
                'preco_gabinete': Decimal('8900.00'),
                'linha': 'Rental'
            }
        ]
        
        for painel_data in paineis_data:
            painel, created = Painel.objects.get_or_create(
                modelo=painel_data['modelo'],
                defaults=painel_data
            )
            if created:
                self.stdout.write(f'Painel "{painel.modelo}" criado')
        
        # Criar controladoras de exemplo
        controladoras_data = [
            {
                'modelo': 'NovaPro UHD Jr',
                'preco': Decimal('2500.00'),
                'ficha_tecnica': 'Controladora para até 3840×2160 pixels, suporta diversos formatos de vídeo, interface Ethernet.'
            },
            {
                'modelo': 'Colorlight A5',
                'preco': Decimal('3200.00'),
                'ficha_tecnica': 'Controladora de alta performance, suporta até 8K, WiFi integrado, aplicativo mobile.'
            },
            {
                'modelo': 'Linsn TS8',
                'preco': Decimal('1800.00'),
                'ficha_tecnica': 'Controladora básica, suporte para até 1920×1080, interface USB e Ethernet.'
            }
        ]
        
        for controladora_data in controladoras_data:
            controladora, created = Controladora.objects.get_or_create(
                modelo=controladora_data['modelo'],
                defaults=controladora_data
            )
            if created:
                self.stdout.write(f'Controladora "{controladora.modelo}" criada')
        
        # Criar sequência anual para o ano atual
        ano_atual = timezone.now().year
        sequencia, created = SequenciaAnual.objects.get_or_create(
            ano=ano_atual,
            defaults={'atual': 0}
        )
        if created:
            self.stdout.write(f'Sequência anual para {ano_atual} criada')
        
        self.stdout.write(self.style.SUCCESS('Dados de teste criados com sucesso!'))
        self.stdout.write('')
        self.stdout.write('Resumo:')
        self.stdout.write(f'- Vendedores: {Vendedor.objects.count()}')
        self.stdout.write(f'- Painéis: {Painel.objects.count()}')
        self.stdout.write(f'- Controladoras: {Controladora.objects.count()}')
        self.stdout.write(f'- Sequências anuais: {SequenciaAnual.objects.count()}')
        self.stdout.write('')
        self.stdout.write('Você pode acessar o admin em /admin/ com usuário admin/admin123')