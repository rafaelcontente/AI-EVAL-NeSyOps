#include "../core/audit.hpp"
#include "../core/metrics.hpp"
#include "../core/models.hpp"
#include "../core/runner.hpp"
#include <pybind11/chrono.h>
#include <pybind11/functional.h> // <-- ADICIONADO: para std::function
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

namespace py = pybind11;
using namespace ai_eval;

PYBIND11_MODULE(_ai_eval_core, m) {
    m.doc() = "AI EVAL Core Engine (C++)";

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
}
