@echo off
echo 🚀 Configurando ambiente de desenvolvimento do Gerador de Orçamento LED Expert
echo ============================================================================

REM Verificar se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python não encontrado. Por favor, instale o Python 3.8+
    pause
    exit /b 1
)

echo ✅ Python encontrado

REM Verificar se pip está instalado
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip não encontrado. Por favor, instale o pip
    pause
    exit /b 1
)

echo ✅ pip encontrado

REM Criar ambiente virtual se não existir
if not exist "venv" (
    echo 📦 Criando ambiente virtual...
    python -m venv venv
    echo ✅ Ambiente virtual criado
) else (
    echo ✅ Ambiente virtual já existe
)

REM Ativar ambiente virtual
echo 🔄 Ativando ambiente virtual...
call venv\Scripts\activate.bat

REM Instalar dependências
echo 📚 Instalando dependências...
pip install -r requirements.txt
echo ✅ Dependências instaladas

REM Copiar arquivo .env se não existir
if not exist ".env" (
    echo 📝 Criando arquivo .env...
    copy .env.example .env
    echo ✅ Arquivo .env criado. Por favor, edite-o com suas configurações.
) else (
    echo ✅ Arquivo .env já existe
)

REM Executar migrações
echo 🗄️  Executando migrações do banco de dados...
python manage.py makemigrations
python manage.py migrate
echo ✅ Migrações executadas

REM Carregar dados iniciais
echo 📊 Carregando dados iniciais...
python manage.py loaddata core\fixtures\initial_data.json
echo ✅ Dados iniciais carregados

REM Criar superusuário
echo 👤 Criando superusuário...
python manage.py createsuperuser

echo.
echo 🎉 Configuração concluída!
echo.
echo Para iniciar o servidor de desenvolvimento:
echo   venv\Scripts\activate
echo   python manage.py runserver
echo.
echo Acesse:
echo   - Interface: http://127.0.0.1:8000/
echo   - Admin: http://127.0.0.1:8000/admin/
echo.
echo Login de teste:
echo   - Usuário: admin
echo   - Senha: (definida durante a criação do superusuário)
pause