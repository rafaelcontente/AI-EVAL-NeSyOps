cmake_minimum_required(VERSION 3.20)
project(ai_eval_core LANGUAGES CXX)

# Ensure all targets are compiled with -fPIC for shared library linking
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

# Ensure all targets are compiled with -fPIC for shared library linking
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

add_compile_options(-Wall -Wextra -Wpedantic -Werror -O2)

find_package(OpenSSL REQUIRED)

include(FetchContent)
FetchContent_Declare(
  googletest
  GIT_REPOSITORY https://github.com/google/googletest.git
  GIT_TAG        v1.15.2
)
set(BUILD_GMOCK OFF CACHE BOOL "" FORCE)
set(INSTALL_GTEST OFF CACHE BOOL "" FORCE)
FetchContent_MakeAvailable(googletest)

target_compile_options(gtest PRIVATE -Wno-character-conversion -Wno-missing-field-initializers)
target_compile_options(gtest_main PRIVATE -Wno-character-conversion -Wno-missing-field-initializers)

FetchContent_Declare(
  pybind11
  GIT_REPOSITORY https://github.com/pybind/pybind11.git
  GIT_TAG        v2.13.6
)
FetchContent_MakeAvailable(pybind11)

add_library(ai_eval_core STATIC
  src/core/models.cpp
  src/core/runner.cpp
  src/core/audit.cpp
  src/core/metrics.cpp
  src/core/mcp/client.cpp
  src/core/mcp/pool.cpp
  src/core/mcp/config.cpp
  src/core/mcp/token_counter.cpp
  src/core/mcp/rate_limiter.cpp
  src/core/mcp/smart_router.cpp
  src/core/symbolic/rules.cpp
  src/core/symbolic/ontology.cpp
  src/core/symbolic/verify.cpp
  src/core/supervision/drift.cpp
  src/core/supervision/kill_switch.cpp
  src/core/supervision/audit_chain.cpp
  src/core/supervision/compliance.cpp
  src/core/supervision/meta_cognition.cpp
  src/core/data/golden.cpp
  src/core/data/generator.cpp
  src/core/data/validator.cpp
  src/core/data/lineage.cpp
  src/core/reporting/template.cpp
  src/core/reporting/report_builder.cpp
  src/core/reporting/audit_exporter.cpp
  src/core/reporting/compliance_report.cpp
  src/core/reporting/model_card.cpp
)
target_include_directories(ai_eval_core PUBLIC src)
target_link_libraries(ai_eval_core PUBLIC OpenSSL::SSL OpenSSL::Crypto)

if(CMAKE_BUILD_TYPE STREQUAL "Debug")
  target_compile_options(ai_eval_core PRIVATE -fsanitize=address -fno-omit-frame-pointer)
  target_link_options(ai_eval_core PRIVATE -fsanitize=address)
endif()

enable_testing()
add_executable(ai_eval_tests
  tests/cpp/test_models.cpp
  tests/cpp/test_runner.cpp
  tests/cpp/test_audit.cpp
  tests/cpp/test_metrics.cpp
  tests/cpp/test_cost.cpp
  tests/cpp/test_mcp_client.cpp
  tests/cpp/test_mcp_pool.cpp
  tests/cpp/test_mcp_fallback.cpp
  tests/cpp/test_rules.cpp
  tests/cpp/test_ontology.cpp
  tests/cpp/test_verify.cpp
  tests/cpp/test_drift.cpp
  tests/cpp/test_kill_switch.cpp
  tests/cpp/test_audit_chain.cpp
  tests/cpp/test_compliance.cpp
  tests/cpp/test_meta_cognition.cpp
  tests/cpp/test_golden.cpp
  tests/cpp/test_generator.cpp
  tests/cpp/test_validator.cpp
  tests/cpp/test_lineage.cpp
  tests/cpp/test_template.cpp
  tests/cpp/test_report_builder.cpp
  tests/cpp/test_audit_exporter.cpp
  tests/cpp/test_compliance_report.cpp
  tests/cpp/test_model_card.cpp
  tests/cpp/test_mcp_config.cpp
  tests/cpp/test_token_counter.cpp
  tests/cpp/test_rate_limiter.cpp
  tests/cpp/test_smart_router.cpp
)
target_link_libraries(ai_eval_tests PRIVATE ai_eval_core gtest_main)
add_test(NAME ai_eval_tests COMMAND ai_eval_tests)

pybind11_add_module(_ai_eval_core src/bindings/python_bindings.cpp)
target_link_libraries(_ai_eval_core PRIVATE ai_eval_core)
