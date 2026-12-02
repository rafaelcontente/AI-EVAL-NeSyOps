import sys
sys.path.insert(0, 'build')
sys.path.insert(0, 'src/python')

print("Teste 1: Importar _ai_eval_core")
import _ai_eval_core as core
print("  ✓ OK")

print("\nTeste 2: Criar DataLineage")
lineage = core.DataLineage()
print(f"  ✓ OK (size={lineage.size})")

print("\nTeste 3: Adicionar nó")
node_id = lineage.add_node("test", "source", "")
print(f"  ✓ OK (node_id={node_id})")

print("\nTeste 4: Importar NeSyPipeline")
from ai_eval.pipeline import NeSyPipeline
print("  ✓ OK")

print("\nTeste 5: Criar pipeline")
pipeline = NeSyPipeline("math")
print("  ✓ OK")

print("\nTeste 6: Executar evaluate")
result = pipeline.evaluate("2+2?", ["2+2=4"], "4")
print(f"  ✓ OK (verdict={result.get('verdict')})")

print("\n✅ Todos os testes passaram!")
