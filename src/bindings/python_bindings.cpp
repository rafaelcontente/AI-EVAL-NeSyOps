#include "../core/audit.hpp"
#include "../core/mcp/client.hpp"
#include "../core/mcp/fallback.hpp"
#include "../core/mcp/pool.hpp"
#include "../core/mcp/provider.hpp"
#include "../core/metrics.hpp"
#include "../core/models.hpp"
#include "../core/runner.hpp"
#include <pybind11/chrono.h>
#include <pybind11/functional.h>
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

namespace py = pybind11;
using namespace ai_eval;

PYBIND11_MODULE(_ai_eval_core, m) {
    m.doc() = "AI EVAL Core Engine (C++)";

    // ========== M1: Core Engine ==========
    py::enum_<Verdict>(m, "Verdict")
        .value("APPROVED", Verdict::APPROVED)
        .value("FLAGGED", Verdict::FLAGGED)
        .value("REJECTED", Verdict::REJECTED);

    py::class_<TestCase>(m, "TestCase")
        .def(py::init<>())
        .def_readwrite("id", &TestCase::id)
        .def_readwrite("domain", &TestCase::domain)
        .def_readwrite("question", &TestCase::question)
        .def_readwrite("context", &TestCase::context)
        .def_readwrite("expected_answer", &TestCase::expected_answer)
        .def_readwrite("tags", &TestCase::tags);

    py::class_<MetricValue>(m, "MetricValue")
        .def(py::init<>())
        .def_readwrite("name", &MetricValue::name)
        .def_readwrite("value", &MetricValue::value)
        .def_readwrite("higher_is_better", &MetricValue::higher_is_better);

    py::class_<EvalResult>(m, "EvalResult")
        .def(py::init<>())
        .def_readwrite("test_id", &EvalResult::test_id)
        .def_readwrite("provider", &EvalResult::provider)
        .def_readwrite("response", &EvalResult::response)
        .def_readwrite("metrics", &EvalResult::metrics)
        .def_readwrite("verdict", &EvalResult::verdict)
        .def_readwrite("confidence", &EvalResult::confidence)
        .def_readwrite("latency_ms", &EvalResult::latency_ms)
        .def_readwrite("cost_eur", &EvalResult::cost_eur)
        .def_readwrite("audit_id", &EvalResult::audit_id);

    py::class_<AuditLog>(m, "AuditLog")
        .def(py::init<>())
        .def("record", &AuditLog::record)
        .def("verify_integrity", &AuditLog::verify_integrity)
        .def("to_json", &AuditLog::to_json)
        .def_property_readonly("entries", &AuditLog::entries);

    py::class_<TestRunner>(m, "TestRunner")
        .def(py::init<ProviderFn, std::string, int, double>(), py::arg("provider"),
             py::arg("provider_name") = "mock", py::arg("max_retries") = 2,
             py::arg("timeout_s") = 30.0)
        .def("run_case", &TestRunner::run_case)
        .def("run_batch", &TestRunner::run_batch)
        .def_property_readonly("audit_log", &TestRunner::audit_log);

    py::class_<AggregateMetrics>(m, "AggregateMetrics")
        .def(py::init<>())
        .def_readonly("mean_latency_ms", &AggregateMetrics::mean_latency_ms)
        .def_readonly("p50_latency_ms", &AggregateMetrics::p50_latency_ms)
        .def_readonly("p95_latency_ms", &AggregateMetrics::p95_latency_ms)
        .def_readonly("p99_latency_ms", &AggregateMetrics::p99_latency_ms)
        .def_readonly("approval_rate", &AggregateMetrics::approval_rate)
        .def_readonly("total_cases", &AggregateMetrics::total_cases);

    m.def("aggregate", &aggregate, "Agrega métricas de múltiplos resultados");
    m.def("percentile", &percentile, "Calcula percentil de vetor de doubles", py::arg("values"),
          py::arg("p"));

    // ========== M2: Metrics ==========
    py::class_<FaithfulnessCalculator>(m, "FaithfulnessCalculator")
        .def(py::init<>())
        .def("compute", &FaithfulnessCalculator::compute, py::arg("response"), py::arg("context"));

    py::class_<AnswerRelevancyCalculator>(m, "AnswerRelevancyCalculator")
        .def(py::init<>())
        .def("compute", &AnswerRelevancyCalculator::compute, py::arg("question"),
             py::arg("response"));

    py::class_<ToxicityScorer::ToxicityResult>(m, "ToxicityResult")
        .def(py::init<>())
        .def_readwrite("score", &ToxicityScorer::ToxicityResult::score)
        .def_readwrite("category", &ToxicityScorer::ToxicityResult::category)
        .def_readwrite("is_safe", &ToxicityScorer::ToxicityResult::is_safe);

    py::class_<ToxicityScorer>(m, "ToxicityScorer")
        .def(py::init<>())
        .def("score", &ToxicityScorer::score, py::arg("response"))
        .def_readwrite("threshold", &ToxicityScorer::threshold);

    py::class_<TokenCount>(m, "TokenCount")
        .def(py::init<>())
        .def_readwrite("input_tokens", &TokenCount::input_tokens)
        .def_readwrite("output_tokens", &TokenCount::output_tokens);

    py::class_<CostModel>(m, "CostModel")
        .def(py::init<>())
        .def_readwrite("provider", &CostModel::provider)
        .def_readwrite("input_price_per_1k_tokens", &CostModel::input_price_per_1k_tokens)
        .def_readwrite("output_price_per_1k_tokens", &CostModel::output_price_per_1k_tokens)
        .def("compute", &CostModel::compute, py::arg("tokens"));

    py::class_<CostCalculator>(m, "CostCalculator")
        .def(py::init<>())
        .def("register_model", &CostCalculator::register_model, py::arg("model"))
        .def("compute", &CostCalculator::compute, py::arg("provider"), py::arg("tokens"))
        .def_property_readonly("models", &CostCalculator::models);

    // ========== M3: MCP Integration ==========
    // ORDEM CRÍTICA: ProviderAdapter (base) ANTES de MockProvider (derivada)
    py::class_<ai_eval::mcp::ProviderAdapter, std::shared_ptr<ai_eval::mcp::ProviderAdapter>>(
        m, "ProviderAdapter");

    py::enum_<ai_eval::mcp::ConnectionStatus>(m, "ConnectionStatus")
        .value("IDLE", ai_eval::mcp::ConnectionStatus::IDLE)
        .value("CONNECTING", ai_eval::mcp::ConnectionStatus::CONNECTING)
        .value("ACTIVE", ai_eval::mcp::ConnectionStatus::ACTIVE)
        .value("ERROR", ai_eval::mcp::ConnectionStatus::ERROR)
        .value("DISCONNECTED", ai_eval::mcp::ConnectionStatus::DISCONNECTED);

    py::class_<ai_eval::mcp::MCPConfig>(m, "MCPConfig")
        .def(py::init<>())
        .def_readwrite("provider_name", &ai_eval::mcp::MCPConfig::provider_name)
        .def_readwrite("endpoint", &ai_eval::mcp::MCPConfig::endpoint)
        .def_readwrite("api_key", &ai_eval::mcp::MCPConfig::api_key)
        .def_readwrite("timeout_s", &ai_eval::mcp::MCPConfig::timeout_s)
        .def_readwrite("max_retries", &ai_eval::mcp::MCPConfig::max_retries)
        .def_readwrite("rate_limit_rpm", &ai_eval::mcp::MCPConfig::rate_limit_rpm);

    py::class_<ai_eval::mcp::MCPConnection, std::shared_ptr<ai_eval::mcp::MCPConnection>>(
        m, "MCPConnection")
        .def(py::init<>())
        .def_readwrite("id", &ai_eval::mcp::MCPConnection::id)
        .def_readwrite("config", &ai_eval::mcp::MCPConnection::config)
        .def_readwrite("status", &ai_eval::mcp::MCPConnection::status)
        .def_readwrite("active_requests", &ai_eval::mcp::MCPConnection::active_requests);

    py::class_<ai_eval::mcp::MCPClientManager>(m, "MCPClientManager")
        .def(py::init<>())
        .def("register_provider", &ai_eval::mcp::MCPClientManager::register_provider,
             py::arg("config"))
        .def("get_connection", &ai_eval::mcp::MCPClientManager::get_connection,
             py::arg("provider_name"))
        .def("release_connection", &ai_eval::mcp::MCPClientManager::release_connection,
             py::arg("connection_id"))
        .def("total_connections", &ai_eval::mcp::MCPClientManager::total_connections)
        .def("active_connections", &ai_eval::mcp::MCPClientManager::active_connections);

    py::class_<ai_eval::mcp::Message>(m, "Message")
        .def(py::init<>())
        .def_readwrite("role", &ai_eval::mcp::Message::role)
        .def_readwrite("content", &ai_eval::mcp::Message::content);

    py::class_<ai_eval::mcp::ProviderResponse>(m, "ProviderResponse")
        .def(py::init<>())
        .def_readwrite("content", &ai_eval::mcp::ProviderResponse::content)
        .def_readwrite("model", &ai_eval::mcp::ProviderResponse::model)
        .def_readwrite("latency_ms", &ai_eval::mcp::ProviderResponse::latency_ms)
        .def_readwrite("input_tokens", &ai_eval::mcp::ProviderResponse::input_tokens)
        .def_readwrite("output_tokens", &ai_eval::mcp::ProviderResponse::output_tokens)
        .def_readwrite("cost_eur", &ai_eval::mcp::ProviderResponse::cost_eur);

    // MockProvider DEPOIS de ProviderAdapter (ordem correta)
    py::class_<ai_eval::mcp::MockProvider, ai_eval::mcp::ProviderAdapter,
               std::shared_ptr<ai_eval::mcp::MockProvider>>(m, "MockProvider")
        .def(py::init<std::string, double>(), py::arg("response") = "mock response",
             py::arg("latency_ms") = 10.0)
        .def("name", &ai_eval::mcp::MockProvider::name)
        .def("complete", &ai_eval::mcp::MockProvider::complete, py::arg("messages"));

    py::class_<ai_eval::mcp::FallbackHandler>(m, "FallbackHandler")
        .def(py::init<>())
        .def("add_provider", &ai_eval::mcp::FallbackHandler::add_provider, py::arg("provider"))
        .def("complete_with_fallback", &ai_eval::mcp::FallbackHandler::complete_with_fallback,
             py::arg("messages"))
        .def("provider_count", &ai_eval::mcp::FallbackHandler::provider_count);
}
