BUILD_DIR = build
PYTHON_DIR = src/python

.PHONY: build test regression format lint clean all

build:
	@mkdir -p $(BUILD_DIR)
	@cd $(BUILD_DIR) && cmake .. -GNinja -DCMAKE_BUILD_TYPE=Release && cmake --build .

build-debug:
	@mkdir -p $(BUILD_DIR)
	@cd $(BUILD_DIR) && cmake .. -GNinja -DCMAKE_BUILD_TYPE=Debug && cmake --build .

test: build
	@cd $(BUILD_DIR) && ctest --output-on-failure
	@.venv/bin/python -m pytest tests/python -v

regression: build
	@.venv/bin/python -m pytest tests/python/test_integration.py -v

format:
	@find src tests -name '*.hpp' -o -name '*.cpp' | xargs clang-format -i
	@.venv/bin/python -m black src/python tests/python 2>/dev/null || true

lint:
	@find src tests -name '*.hpp' -o -name '*.cpp' | xargs clang-format --dry-run --Werror

clean:
	@rm -rf $(BUILD_DIR) __pycache__ .pytest_cache

all: format lint build test regression

serve:
	@.venv/bin/python -m uvicorn ai_eval.api:app --reload --host 0.0.0.0 --port 8000

test-data-batteries:
	@.venv/bin/python examples/run_data_batteries.py

test-representation-batteries:
	@.venv/bin/python examples/run_representation_batteries.py

test-reasoning-batteries:
	@.venv/bin/python examples/run_reasoning_batteries.py

test-action-batteries:
	@.venv/bin/python examples/run_action_batteries.py

test-verification-batteries:
	@.venv/bin/python examples/run_verification_batteries.py

test-explainability-batteries:
	@.venv/bin/python examples/run_explainability_batteries.py

test-interaction-batteries:
	@.venv/bin/python examples/run_interaction_batteries.py

test-all-batteries:
	@.venv/bin/python examples/run_all_batteries.py
test-interaction:
	@echo "Executando baterias de Interação e Interface..."
	@PYTHONPATH=$(shell pwd)/src/python .venv/bin/python -m pytest tests/python/test_interaction_batteries.py -v

test-all-batteries:
	@echo "Executando todas as baterias..."
	@PYTHONPATH=$(shell pwd)/src/python .venv/bin/python -m pytest tests/python/test_*_batteries.py -v
