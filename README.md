# Gerador Automático de Orçamento - LED Expert

Sistema web em Django para criação automática de orçamentos de painéis de LED.

## Funcionalidades

- ✅ Cadastro de vendedores, painéis e controladoras
- ✅ Criação de orçamentos com wizard passo a passo
- ✅ Cálculo automático de valores e medidas
- ✅ Geração de PDF no padrão visual definido
- ✅ Interface administrativa completa
- ✅ Catálogo de produtos com filtros
- ✅ Validação de moeda PT-BR (vírgula como separador decimal)
- ✅ Cálculo de receive cards automáticos
- ✅ Sistema de desconto aplicado apenas a gabinetes + controladoras

## Tecnologias

- **Backend**: Django 5.0
- **Banco de Dados**: SQLite (desenvolvimento) / PostgreSQL (produção)
- **PDF Generation**: xhtml2pdf
- **Frontend**: Bootstrap 5, jQuery
- **Deploy**: Railway (configurado)

## Instalação Local

### Pré-requisitos

- Python 3.8+
- pip
- virtualenv (recomendado)

### Passo a Passo

1. **Clone o repositório**
   ```bash
   git clone <url-do-repositorio>
   cd gerador-orcamento
   ```

2. **Crie um ambiente virtual**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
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

7. **Carregue dados de exemplo (opcional)**
   ```bash
   python manage.py loaddata core/fixtures/initial_data.json
   ```

8. **Inicie o servidor de desenvolvimento**
   ```bash
   python manage.py runserver
   ```

9. **Acesse a aplicação**
   - Interface: http://127.0.0.1:8000/
   - Admin: http://127.0.0.1:8000/admin/

## Configuração do VS Code

### Extensões Recomendadas

1. **Python** - Microsoft
2. **Django** - Baptiste Darthenay
3. **Pylance** - Microsoft
4. **Python Test Explorer** - Microsoft
5. **SQLite** - alexcvzz
6. **Bootstrap 5 Quick Snippets** - Vishal

### Configuração do VS Code

Crie um arquivo `.vscode/settings.json`:

```json
{
    "python.defaultInterpreterPath": "./venv/Scripts/python.exe",
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": true,
    "python.formatting.provider": "black",
    "editor.formatOnSave": true,
    "files.associations": {
        "*.html": "html"
    },
    "emmet.includeLanguages": {
        "django-html": "html"
    },
    "django-html.indent": true
}
```

## Estrutura do Projeto

```
gerador_orcamento/
├── gerador_orcamento/          # Configurações do projeto
├── core/                       # App principal (models, admin, utils)
├── orcamentos/                 # App de orçamentos (views, forms, PDF)
├── catalogo/                   # App de catálogo (views de produtos)
├── templates/                  # Templates HTML
├── static/                     # Arquivos estáticos
├── media/                      # Arquivos de mídia
├── pdfs/                       # PDFs gerados
├── requirements.txt            # Dependências
├── Procfile                   # Configuração do Railway
└── README.md                  # Este arquivo
```

## Uso

### 1. Acesso ao Sistema

- **Login**: Use o superusuário criado ou crie usuários através do admin
- **Admin**: Acesse `/admin/` para gerenciar vendedores, painéis e controladoras

### 2. Criando um Orçamento

1. Acesse "Novo Orçamento"
2. Preencha as informações básicas (cliente, vendedor, desconto)
3. Adicione itens:
   - **Catálogo**: Selecione painéis existentes
   - **Personalizado**: Defina dimensões para cálculo por m²
   - **Controladoras**: Adicione controladoras necessárias
4. Informe dados de frete (opcional)
5. Revise e salve o orçamento

### 3. Gerando PDF

- Na lista de orçamentos, clique no ícone de PDF
- Ou acesse o detalhe do orçamento e clique em "Gerar PDF"

### 4. Catálogo de Produtos

- Acesse `/catalogo/` para ver todos os produtos
- Use os filtros para encontrar produtos específicos
- Clique em "Ver Detalhes" para mais informações

## Deploy no Railway

1. **Crie uma conta no Railway**
2. **Instale a CLI do Railway**
   ```bash
   npm install -g @railway/cli
   ```
3. **Faça login**
   ```bash
   railway login
   ```
4. **Inicialize o projeto**
   ```bash
   railway init
   ```
5. **Configure as variáveis de ambiente**
   ```bash
   railway variables
   ```
6. **Faça o deploy**
   ```bash
   railway up
   ```

## Variáveis de Ambiente

| Variável | Descrição | Valor Padrão |
|----------|-----------|-------------|
| `DEBUG` | Modo debug | `True` |
| `SECRET_KEY` | Chave secreta do Django | Gerada automaticamente |
| `DATABASE_URL` | URL do banco de dados | `sqlite:///db.sqlite3` |
| `DJANGO_SETTINGS_MODULE` | Módulo de settings | `gerador_orcamento.settings` |

## Validações e Regras de Negócio

### Moeda
- **Entrada**: Deve usar vírgula como separador decimal (ex: "1.000,00")
- **Validação**: Rejeita entradas com ponto decimal
- **Exibição**: Formato PT-BR (R$ 1.000.000,00)

### Medidas
- **Entrada**: Aceita vírgula ou ponto
- **Normalização**: Convertida internamente para ponto
- **Exibição**: 2 casas decimais (ex: "1,92 m")

### Cálculos
- **Painel Personalizado**: Preço por m²
- **Receive Cards**: Calculado automaticamente
- **Frete**: Cálculo baseado em distância e horas de viagem
- **Desconto**: Aplicado apenas a gabinetes + controladoras

## Contribuição

1. Faça um fork do projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## Licença

Este projeto está sob licença MIT.