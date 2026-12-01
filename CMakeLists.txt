cmake_minimum_required(VERSION 3.20)
project(ai_eval_core LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

# Flags de qualidade para o nosso código (não para deps externas)
add_compile_options(-Wall -Wextra -Wpedantic -Werror -O2)

# OpenSSL para SHA-256
find_package(OpenSSL REQUIRED)

# Google Test — v1.15.2 corrige bug char8_t com AppleClang 21
include(FetchContent)
FetchContent_Declare(
  googletest
  GIT_REPOSITORY https://github.com/google/googletest.git
  GIT_TAG        v1.15.2
)
# Suprimir warnings do gtest antes de o buildar
set(BUILD_GMOCK OFF CACHE BOOL "" FORCE)
set(INSTALL_GTEST OFF CACHE BOOL "" FORCE)
FetchContent_MakeAvailable(googletest)

# Suprimir -Wcharacter-conversion e -Wmissing-field-initializers no gtest
target_compile_options(gtest PRIVATE -Wno-character-conversion -Wno-missing-field-initializers)
target_compile_options(gtest_main PRIVATE -Wno-character-conversion -Wno-missing-field-initializers)

# pybind11
FetchContent_Declare(
  pybind11
  GIT_REPOSITORY https://github.com/pybind/pybind11.git
  GIT_TAG        v2.13.6
)
FetchContent_MakeAvailable(pybind11)

# Biblioteca estática do core
add_library(ai_eval_core STATIC
  src/core/models.cpp
  src/core/runner.cpp
  src/core/audit.cpp
  src/core/metrics.cpp
)
target_include_directories(ai_eval_core PUBLIC src)
target_link_libraries(ai_eval_core PUBLIC OpenSSL::SSL OpenSSL::Crypto)

# ASan em debug
if(CMAKE_BUILD_TYPE STREQUAL "Debug")
  target_compile_options(ai_eval_core PRIVATE -fsanitize=address -fno-omit-frame-pointer)
  target_link_options(ai_eval_core PRIVATE -fsanitize=address)
endif()

# Executável de testes C++
enable_testing()
add_executable(ai_eval_tests
  tests/cpp/test_models.cpp
  tests/cpp/test_runner.cpp
  tests/cpp/test_audit.cpp
)
target_link_libraries(ai_eval_tests PRIVATE ai_eval_core gtest_main)
add_test(NAME ai_eval_tests COMMAND ai_eval_tests)

# Módulo Python via pybind11
pybind11_add_module(_ai_eval_core src/bindings/python_bindings.cpp)
target_link_libraries(_ai_eval_core PRIVATE ai_eval_core)
