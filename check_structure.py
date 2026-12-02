import os
from pathlib import Path

def check_structure():
    print("🔍 Verificando estrutura do projeto AI EVAL...")
    print("=" * 60)
    
    # Estrutura esperada
    expected_dirs = [
        "src/python/ai_eval",
        "src/python/ai_eval/sdk",
        "src/python/ai_eval/cli",
        "src/python/ai_eval/llm",
        "src/python/ai_eval/validators",
        "tests",
        "examples",
        "docs"
    ]
    
    expected_files = [
        "README.md",
        "pyproject.toml",
        "Makefile",
        "src/python/ai_eval/__init__.py",
        "src/python/ai_eval/core.py",
    ]
    
    print("\n📁 Diretórios:")
    for d in expected_dirs:
        exists = os.path.exists(d)
        symbol = "✅" if exists else "❌"
        print(f"  {symbol} {d}")
        if exists and os.path.isdir(d):
            files = [f for f in os.listdir(d) if not f.startswith('.')]
            if files:
                for f in sorted(files)[:5]:
                    print(f"      └─ {f}")
                if len(files) > 5:
                    print(f"      └─ ... ({len(files) - 5} mais)")
    
    print("\n📄 Ficheiros:")
    for f in expected_files:
        exists = os.path.exists(f)
        symbol = "✅" if exists else "❌"
        print(f"  {symbol} {f}")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    check_structure()
