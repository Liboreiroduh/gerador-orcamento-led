#!/bin/bash

# Script para configurar o ambiente de desenvolvimento

echo "🚀 Configurando ambiente de desenvolvimento do Gerador de Orçamento LED Expert"
echo "============================================================================"

# Verificar se Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 não encontrado. Por favor, instale o Python 3.8+"
    exit 1
fi

echo "✅ Python 3 encontrado"

# Verificar se pip está instalado
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 não encontrado. Por favor, instale o pip3"
    exit 1
fi

echo "✅ pip3 encontrado"

# Criar ambiente virtual se não existir
if [ ! -d "venv" ]; then
    echo "📦 Criando ambiente virtual..."
    python3 -m venv venv
    echo "✅ Ambiente virtual criado"
else
    echo "✅ Ambiente virtual já existe"
fi

# Ativar ambiente virtual
echo "🔄 Ativando ambiente virtual..."
source venv/bin/activate

# Instalar dependências
echo "📚 Instalando dependências..."
pip install -r requirements.txt
echo "✅ Dependências instaladas"

# Copiar arquivo .env se não existir
if [ ! -f ".env" ]; then
    echo "📝 Criando arquivo .env..."
    cp .env.example .env
    echo "✅ Arquivo .env criado. Por favor, edite-o com suas configurações."
else
    echo "✅ Arquivo .env já existe"
fi

# Executar migrações
echo "🗄️  Executando migrações do banco de dados..."
python manage.py makemigrations
python manage.py migrate
echo "✅ Migrações executadas"

# Carregar dados iniciais
echo "📊 Carregando dados iniciais..."
python manage.py loaddata core/fixtures/initial_data.json
echo "✅ Dados iniciais carregados"

# Criar superusuário (interativo)
echo "👤 Criando superusuário..."
python manage.py createsuperuser

echo ""
echo "🎉 Configuração concluída!"
echo ""
echo "Para iniciar o servidor de desenvolvimento:"
echo "  source venv/bin/activate"
echo "  python manage.py runserver"
echo ""
echo "Acesse:"
echo "  - Interface: http://127.0.0.1:8000/"
echo "  - Admin: http://127.0.0.1:8000/admin/"
echo ""
echo "Login de teste:"
echo "  - Usuário: admin"
echo "  - Senha: (definida durante a criação do superusuário)"