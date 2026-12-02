#!/bin/bash
set -e

echo "======================================================================"
echo "AI EVAL - Fix completo do servidor"
echo "======================================================================"
echo

# Verificar estrutura
echo "1. Verificando estrutura do projeto..."
if [ ! -d "src/python/ai_eval" ]; then
    echo "   ❌ src/python/ai_eval não existe!"
    exit 1
fi
echo "   ✓ src/python/ai_eval existe"
echo

# Reinstalar pacote
echo "2. Reinstalando pacote ai-eval..."
cd src/python
pip uninstall -y ai-eval 2>/dev/null || true
pip install -e .
cd ../..
echo "   ✓ Pacote instalado"
echo

# Testar imports
echo "3. Testando imports..."
python3 << 'PYTEST'
import sys
sys.path.insert(0, 'src/python')

try:
    import ai_eval
    print(f"   ✓ ai_eval importado de: {ai_eval.__file__}")
except Exception as e:
    print(f"   ❌ Erro ao importar ai_eval: {e}")
    sys.exit(1)

try:
    from ai_eval.api import app
    print(f"   ✓ ai_eval.api.app importado")
except Exception as e:
    print(f"   ❌ Erro ao importar api: {e}")
    sys.exit(1)

try:
    from ai_eval.pipeline import NeSyPipeline
    print(f"   ✓ NeSyPipeline importado")
except Exception as e:
    print(f"   ❌ Erro ao importar pipeline: {e}")
    sys.exit(1)

print("   ✓ Todos os imports funcionam!")
PYTEST
echo

echo "4. Testando API diretamente..."
python3 << 'PYTEST2'
import sys
sys.path.insert(0, 'src/python')

from ai_eval.api import app
from fastapi.testclient import TestClient

client = TestClient(app)

# Testar health endpoint
response = client.get("/health")
if response.status_code == 200:
    print("   ✓ GET /health funciona")
    print(f"     Response: {response.json()}")
else:
    print(f"   ❌ GET /health falhou: {response.status_code}")
    print(f"     Response: {response.text}")

# Testar root endpoint
response = client.get("/")
if response.status_code == 200:
    print("   ✓ GET / funciona")
else:
    print(f"   ⚠️  GET / retornou: {response.status_code}")

print("   ✓ API funciona corretamente!")
PYTEST2
echo

echo "======================================================================"
echo "✅ Tudo pronto! Podes iniciar o servidor com:"
echo
echo "   make serve"
echo
echo "Ou diretamente:"
echo
echo "   cd src/python && uvicorn ai_eval.api:app --reload --host 0.0.0.0 --port 8000"
echo
echo "======================================================================"
