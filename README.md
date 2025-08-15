# Gerador Automático de Orçamento - LED Expert

Sistema web em Django para criação automática de orçamentos para vendedores de painéis de LED.

## Funcionalidades

- 📋 Criação de orçamentos com produtos do catálogo
- 🏪 Catálogo de painéis (gabinetes) e controladoras
- 📊 Cálculos automáticos de preços e medidas
- 📄 Geração de PDF no padrão visual definido
- 💱 Formatação monetária em PT-BR
- 🔐 Sistema de autenticação de usuários
- 📱 Interface responsiva e moderna

## Tecnologias Utilizadas

- **Backend**: Django 5.0
- **Banco de Dados**: SQLite (desenvolvimento) / PostgreSQL (produção)
- **PDF Generation**: xhtml2pdf
- **Frontend**: Bootstrap 5, jQuery
- **Deploy**: Railway

## Instalação Local

### Pré-requisitos

- Python 3.11+
- pip
- virtualenv (opcional)

### Passos

1. **Clone o repositório**
   ```bash
   git clone <repository-url>
   cd gerador-orcamento
   ```

2. **Crie um ambiente virtual**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

3. **Instale as dependências**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure as variáveis de ambiente**
   ```bash
   cp .env.example .env
   # Edite o arquivo .env com suas configurações
   ```

5. **Execute as migrações**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Crie um superusuário**
   ```bash
   python manage.py createsuperuser
   ```

7. **Inicie o servidor de desenvolvimento**
   ```bash
   python manage.py runserver
   ```

8. **Acesse a aplicação**
   - Interface: http://localhost:8000
   - Admin: http://localhost:8000/admin

## Configuração Inicial

### 1. Cadastre Vendedores

Acesse o admin Django em `/admin/core/vendedor/` e cadastre os vendedores.

### 2. Cadastre Produtos

- **Painéis**: `/admin/core/painel/`
- **Controladoras**: `/admin/core/controladora/`

### 3. Exemplo de Dados para Teste

```python
# Exemplo de painel
Painel.objects.create(
    modelo="P3 Outdoor",
    tipo="outdoor",
    pixel_pitch="P3",
    largura_mm=960,
    altura_mm=960,
    preco_gabinete=18733.13,
    linha="Rental"
)

# Exemplo de controladora
Controladora.objects.create(
    modelo="NovaPro UHD Jr",
    preco=2500.00,
    ficha_tecnica="Controladora para até 3840×2160 pixels"
)
```

## Deploy no Railway

### 1. Prepare o Projeto

Certifique-se de que todos os arquivos de deploy estão presentes:
- `requirements.txt`
- `Procfile`
- `runtime.txt`
- `.env.example`

### 2. Conecte ao Railway

```bash
# Instale a CLI do Railway
npm install -g @railway/cli

# Faça login
railway login

# Inicialize o projeto
railway init
```

### 3. Configure as Variáveis de Ambiente

No painel do Railway, configure as seguintes variáveis:

```bash
# Django Settings
DEBUG=False
SECRET_KEY=sua-chave-secreta-aleatoria
DATABASE_URL=postgresql://user:pass@host:port/dbname
STATIC_ROOT=/app/staticfiles

# Security Settings
SECURE_BROWSER_XSS_FILTER=True
SECURE_CONTENT_TYPE_NOSNIFF=True
SECURE_HSTS_INCLUDE_SUBDOMAINS=True
SECURE_HSTS_PRELOAD=True
SECURE_HSTS_SECONDS=31536000
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
```

### 4. Faça o Deploy

```bash
# Adicione os arquivos ao git
git add .
git commit -m "Initial commit"

# Envie para o Railway
railway up
```

### 5. Pós-Deploy

Após o deploy, execute as migrações no ambiente de produção:

```bash
railway run python manage.py migrate
railway run python manage.py createsuperuser
```

## Estrutura do Projeto

```
gerador-orcamento/
├── gerador_orcamento/          # Configuração do projeto Django
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── core/                       # App principal (models, admin, utils)
│   ├── models.py              # Modelos de dados
│   ├── admin.py               # Configuração do admin
│   ├── utils.py               # Funções utilitárias
│   └── ...
├── orcamentos/                # App de orçamentos
│   ├── views.py               # Views e lógica de negócio
│   ├── forms.py               # Formulários
│   ├── utils.py               # Utils específicos
│   └── ...
├── catalogo/                  # App de catálogo
│   ├── views.py               # Views do catálogo
│   └── ...
├── templates/                 # Templates HTML
│   ├── base/                  # Templates base
│   ├── orcamentos/            # Templates de orçamentos
│   ├── catalogo/              # Templates do catálogo
│   └── ...
├── static/                    # Arquivos estáticos
├── media/                     # Arquivos de mídia
├── requirements.txt           # Dependências Python
├── Procfile                  # Configuração do Railway
├── runtime.txt               # Versão do Python
├── .env.example              # Exemplo de variáveis de ambiente
└── manage.py                 # Script de gerenciamento Django
```

## Uso da Aplicação

### 1. Criar Orçamento

1. Acesse `/orcamentos/novo/`
2. Preencha as informações básicas (cliente, vendedor, desconto)
3. Adicione itens do catálogo ou personalizados
4. Configure frete e opções adicionais
5. Revise e salve o orçamento

### 2. Gerar PDF

Após criar um orçamento, clique em "Gerar PDF" para baixar o arquivo completo com:
- Capa e informações da empresa
- Orçamento detalhado
- Fichas técnicas dos produtos
- Condições de pagamento

### 3. Gerenciar Produtos

Acesse o admin Django (`/admin/`) para:
- Cadastrar/editar painéis e controladoras
- Gerenciar vendedores
- Visualizar e editar orçamentos

## Formatos e Validações

### Moeda (PT-BR)
- **Entrada**: Use vírgula como separador decimal (ex: `1.000,50`)
- **Validação**: Rejeita pontos como separador decimal
- **Exibição**: `R$ 1.000,50`

### Medidas
- **Entrada**: Aceita vírgula ou ponto (ex: `2,50` ou `2.50`)
- **Normalização**: Armazenado como Decimal
- **Exibição**: 2 casas decimais (ex: `2,50 m`)

### Cálculos Automáticos

- **Painel Personalizado**: Preço por m² = Preço gabinete / Área gabinete
- **Receive Cards**: Calculado baseado nas dimensões do painel
- **Frete**: Combustível + Diárias baseado em distância e tempo
- **Desconto**: Aplicado apenas sobre gabinetes + controladoras

## Personalização

### Layout do PDF

Os templates HTML para geração de PDF estão em:
- `templates/orcamentos/pdf/orcamento_completo.html`

Para personalizar:
- Altere cores e fontes no CSS
- Modifique a estrutura das tabelas
- Adicione/remova seções conforme necessário

### Interface Web

Os templates principais estão em:
- `templates/base/base.html` (template base)
- `templates/orcamentos/` (templates de orçamentos)
- `templates/catalogo/` (templates do catálogo)

## Troubleshooting

### Problemas Comuns

1. **Erro de permissão no PDF**
   - Verifique se o diretório `pdfs/` tem permissão de escrita
   - Certifique-se de que todas as dependências estão instaladas

2. **Formatação de moeda incorreta**
   - Verifique as configurações de locale no sistema
   - Use sempre vírgula como separador decimal

3. **Erro no deploy**
   - Verifique todas as variáveis de ambiente
   - Execute `python manage.py check` para validar a configuração

### Logs

Em produção, verifique os logs no Railway:
```bash
railway logs
```

## Contribuição

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/nova-feature`)
3. Commit suas mudanças (`git commit -am 'Add new feature'`)
4. Push para a branch (`git push origin feature/nova-feature`)
5. Crie um Pull Request

## Licença

Este projeto está sob licença MIT. Veja o arquivo LICENSE para mais detalhes.

## Suporte

Para dúvidas ou suporte:
- Email: contato@ledexpert.com.br
- Issues: [GitHub Issues](link-para-issues)

---

**LED Expert** - Soluções em Painéis de LED