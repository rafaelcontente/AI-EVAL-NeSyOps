#!/bin/bash
set -e

echo "========================================================================"
echo "AI EVAL — Fix completo do ambiente"
echo "========================================================================"
echo

# Verificar que estamos na raiz do projeto
if [ ! -f "Makefile" ] || [ ! -d "src/python/ai_eval" ]; then
    echo "❌ Erro: Este script deve ser executado na raiz do projeto AI EVAL"
    exit 1
fi

echo "1. Verificando estrutura..."
echo "   ✓ Raiz do projeto: $(pwd)"
echo "   ✓ src/python/ai_eval existe"
echo

# Corrigir __init__.py do interaction (remover \n literal)
echo "2. Corrigindo src/python/ai_eval/interaction/__init__.py..."
cat > src/python/ai_eval/interaction/__init__.py << 'EOF'
"""Interaction module for AI EVAL.

Provides validators for instruction following and query generation.
"""

from .output_validator import OutputValidator
from .query_validator import QueryValidator

__all__ = ["OutputValidator", "QueryValidator"]
EOF
echo "   ✓ Corrigido"
echo

# Corrigir __init__.py principal
echo "3. Corrigindo src/python/ai_eval/__init__.py..."
cat > src/python/ai_eval/__init__.py << 'EOF'
"""AI EVAL NeSyOps — Neuro-Symbolic Evaluation Framework.

A production-grade framework for evaluating LLM outputs with
neuro-symbolic verification, audit trails, and compliance checks.
"""

import os as _os
import sys as _sys

# Auto-discover the C++ core from build/
_pkg_dir = _os.path.dirname(_os.path.abspath(__file__))
_repo_root = _os.path.abspath(_os.path.join(_pkg_dir, "..", "..", ".."))
_build_dir = _os.path.join(_repo_root, "build")

if _build_dir not in _sys.path and _os.path.isdir(_build_dir):
    _sys.path.insert(0, _build_dir)

# Validate C++ core availability
try:
    import _ai_eval_core  # noqa: F401
except ImportError as e:
    raise ImportError(
        f"Cannot load _ai_eval_core from {_build_dir}. "
        "Run 'make build' first to compile the C++ core."
    ) from e

__version__ = "1.0.0"
__author__ = "Rafael Contente"

from .pipeline import NeSyPipeline
from .orchestrator import NeSyOrchestrator

__all__ = [
    "NeSyPipeline",
    "NeSyOrchestrator",
]
EOF
echo "   ✓ Corrigido"
echo

# Reinstalar o pacote
echo "4. Reinstalando pacote ai-eval..."
cd src/python
pip uninstall -y ai-eval 2>/dev/null || true
pip install -e . --quiet
cd ../..
echo "   ✓ Pacote instalado"
echo

# Testar imports
echo "5. Testando imports..."
python3 -c "
import sys
sys.path.insert(0, 'build')
try:
    from ai_eval import NeSyPipeline, NeSyOrchestrator
    print('   ✓ ai_eval importa com sucesso')
    print(f'   ✓ NeSyPipeline: {NeSyPipeline}')
    print(f'   ✓ NeSyOrchestrator: {NeSyOrchestrator}')
except Exception as e:
    print(f'   ❌ Erro ao importar: {e}')
    sys.exit(1)
"
echo

# Testar API
echo "6. Testando API FastAPI..."
python3 -c "
try:
    from ai_eval.api import app
    print('   ✓ ai_eval.api importa com sucesso')
    print(f'   ✓ FastAPI app: {app}')
    print(f'   ✓ Rotas: {len(app.routes)} endpoints')
except Exception as e:
    print(f'   ❌ Erro ao importar API: {e}')
    import traceback
    traceback.print_exc()
    sys.exit(1)
"
echo

echo "========================================================================"
echo "✅ Fix completo! Pronto para iniciar servidor"
echo "========================================================================"
echo
echo "Para iniciar o servidor:"
echo "  make serve"
echo
echo "Ou diretamente:"
echo "  uvicorn ai_eval.api:app --reload --host 0.0.0.0 --port 8000"
echo

