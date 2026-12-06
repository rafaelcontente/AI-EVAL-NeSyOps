#include <memory>
#include <string>
#include "../core/audit.hpp"
#include "../core/data/generator.hpp"
#include "../core/data/golden.hpp"
#include "../core/data/lineage.hpp"
#include "../core/data/validator.hpp"
#include "../core/mcp/client.hpp"
#include "../core/mcp/fallback.hpp"
#include "../core/mcp/pool.hpp"
#include "../core/mcp/provider.hpp"
#include "../core/mcp/rate_limiter.hpp"
#include "../core/mcp/smart_router.hpp"
#include "../core/mcp/token_counter.hpp"
#include "../core/metrics.hpp"
#include "../core/models.hpp"
#include "../core/reporting/audit_exporter.hpp"
#include "../core/reporting/compliance_report.hpp"
#include "../core/reporting/model_card.hpp"
#include "../core/reporting/report_builder.hpp"
#include "../core/reporting/template.hpp"
#include "../core/runner.hpp"
#include "../core/supervision/audit_chain.hpp"
#include "../core/supervision/compliance.hpp"
#include "../core/supervision/drift.hpp"
#include "../core/supervision/kill_switch.hpp"
#include "../core/supervision/meta_cognition.hpp"
#include "../core/symbolic/ontology.hpp"
#include "../core/symbolic/rules.hpp"
#include "../core/symbolic/verify.hpp"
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

    // ========== M4: Neuro-Symbolic ==========
    py::enum_<ai_eval::symbolic::Op>(m, "Op")
        .value("EQ", ai_eval::symbolic::Op::EQ)
        .value("NE", ai_eval::symbolic::Op::NE)
        .value("IN", ai_eval::symbolic::Op::IN)
        .value("NOT_IN", ai_eval::symbolic::Op::NOT_IN)
        .value("EXISTS", ai_eval::symbolic::Op::EXISTS)
        .value("NOT_EXISTS", ai_eval::symbolic::Op::NOT_EXISTS);

    py::enum_<ai_eval::symbolic::Severity>(m, "Severity")
        .value("HARD", ai_eval::symbolic::Severity::HARD)
        .value("SOFT", ai_eval::symbolic::Severity::SOFT);

    py::class_<ai_eval::symbolic::Condition>(m, "Condition")
        .def(py::init<>())
        .def_readwrite("key", &ai_eval::symbolic::Condition::key)
        .def_readwrite("op", &ai_eval::symbolic::Condition::op)
        .def_readwrite("values", &ai_eval::symbolic::Condition::values);

    py::class_<ai_eval::symbolic::Rule>(m, "Rule")
        .def(py::init<>())
        .def_readwrite("id", &ai_eval::symbolic::Rule::id)
        .def_readwrite("conditions", &ai_eval::symbolic::Rule::conditions)
        .def_readwrite("conclusion_key", &ai_eval::symbolic::Rule::conclusion_key)
        .def_readwrite("conclusion_value", &ai_eval::symbolic::Rule::conclusion_value)
        .def_readwrite("severity", &ai_eval::symbolic::Rule::severity)
        .def_readwrite("description", &ai_eval::symbolic::Rule::description);

    py::class_<ai_eval::symbolic::Violation>(m, "Violation")
        .def(py::init<>())
        .def_readwrite("rule_id", &ai_eval::symbolic::Violation::rule_id)
        .def_readwrite("message", &ai_eval::symbolic::Violation::message)
        .def_readwrite("severity", &ai_eval::symbolic::Violation::severity)
        .def_readwrite("explanation", &ai_eval::symbolic::Violation::explanation);

    py::class_<ai_eval::symbolic::RuleEngine>(m, "RuleEngine")
        .def(py::init<>())
        .def("add_rule", &ai_eval::symbolic::RuleEngine::add_rule, py::arg("rule"))
        .def("check", &ai_eval::symbolic::RuleEngine::check, py::arg("store"))
        .def("rule_count", &ai_eval::symbolic::RuleEngine::rule_count);

    py::class_<ai_eval::symbolic::Ontology>(m, "Ontology")
        .def(py::init<>())
        .def("add_class", &ai_eval::symbolic::Ontology::add_class, py::arg("cls"),
             py::arg("parent") = "")
        .def("add_property", &ai_eval::symbolic::Ontology::add_property, py::arg("prop"),
             py::arg("domain"), py::arg("range"))
        .def("is_subclass_of", &ai_eval::symbolic::Ontology::is_subclass_of)
        .def("validate_triple", &ai_eval::symbolic::Ontology::validate_triple)
        .def_property_readonly("last_error", &ai_eval::symbolic::Ontology::last_error);

    py::enum_<ai_eval::symbolic::Decision>(m, "Decision")
        .value("APPROVE", ai_eval::symbolic::Decision::APPROVE)
        .value("FLAG", ai_eval::symbolic::Decision::FLAG)
        .value("ESCALATE", ai_eval::symbolic::Decision::ESCALATE)
        .value("REJECT", ai_eval::symbolic::Decision::REJECT);

    py::class_<ai_eval::symbolic::VerifyResult>(m, "VerifyResult")
        .def(py::init<>())
        .def_readwrite("ontologically_valid", &ai_eval::symbolic::VerifyResult::ontologically_valid)
        .def_readwrite("violations", &ai_eval::symbolic::VerifyResult::violations)
        .def_readwrite("confidence", &ai_eval::symbolic::VerifyResult::confidence)
        .def_readwrite("decision", &ai_eval::symbolic::VerifyResult::decision)
        .def_readwrite("reason", &ai_eval::symbolic::VerifyResult::reason);

    py::class_<ai_eval::symbolic::ConfidenceAssessor>(m, "ConfidenceAssessor")
        .def(py::init<>())
        .def_readwrite("hard_violation_penalty",
                       &ai_eval::symbolic::ConfidenceAssessor::hard_violation_penalty)
        .def_readwrite("soft_violation_penalty",
                       &ai_eval::symbolic::ConfidenceAssessor::soft_violation_penalty)
        .def_readwrite("approve_threshold",
                       &ai_eval::symbolic::ConfidenceAssessor::approve_threshold)
        .def_readwrite("escalate_threshold",
                       &ai_eval::symbolic::ConfidenceAssessor::escalate_threshold)
        .def("assess", &ai_eval::symbolic::ConfidenceAssessor::assess, py::arg("violations"),
             py::arg("neural_score"), py::arg("ontologically_valid"), py::arg("context") = "")
        .def_static("conformal_interval",
                    &ai_eval::symbolic::ConfidenceAssessor::conformal_interval, py::arg("point"),
                    py::arg("uncertainty"), py::arg("alpha") = 0.05);

    // ========== M5: Supervision & NeSyOps ==========
    py::enum_<ai_eval::supervision::DriftStatus>(m, "DriftStatus")
        .value("STABLE", ai_eval::supervision::DriftStatus::STABLE)
        .value("WARNING", ai_eval::supervision::DriftStatus::WARNING)
        .value("CRITICAL", ai_eval::supervision::DriftStatus::CRITICAL);

    py::class_<ai_eval::supervision::DriftReport>(m, "DriftReport")
        .def(py::init<>())
        .def_readwrite("status", &ai_eval::supervision::DriftReport::status)
        .def_readwrite("embedding_drift", &ai_eval::supervision::DriftReport::embedding_drift)
        .def_readwrite("data_drift", &ai_eval::supervision::DriftReport::data_drift)
        .def_readwrite("explanation", &ai_eval::supervision::DriftReport::explanation);

    py::class_<ai_eval::supervision::DriftDetector>(m, "DriftDetector")
        .def(py::init<double, double>(), py::arg("embedding_threshold") = 0.1,
             py::arg("data_threshold") = 0.2)
        .def("set_baseline", &ai_eval::supervision::DriftDetector::set_baseline)
        .def("detect", &ai_eval::supervision::DriftDetector::detect)
        .def("reset", &ai_eval::supervision::DriftDetector::reset);

    py::enum_<ai_eval::supervision::KillState>(m, "KillState")
        .value("ARMED", ai_eval::supervision::KillState::ARMED)
        .value("TRIGGERED", ai_eval::supervision::KillState::TRIGGERED)
        .value("MANUAL_OVERRIDE", ai_eval::supervision::KillState::MANUAL_OVERRIDE);

    py::class_<ai_eval::supervision::KillReport>(m, "KillReport")
        .def(py::init<>())
        .def_readwrite("state", &ai_eval::supervision::KillReport::state)
        .def_readwrite("reason", &ai_eval::supervision::KillReport::reason);

    py::class_<ai_eval::supervision::KillSwitch>(m, "KillSwitch")
        .def(py::init<>())
        .def("evaluate", &ai_eval::supervision::KillSwitch::evaluate)
        .def("trigger_manual", &ai_eval::supervision::KillSwitch::trigger_manual)
        .def("reset", &ai_eval::supervision::KillSwitch::reset);

    py::class_<ai_eval::supervision::AuditChain>(m, "AuditChain")
        .def(py::init<>())
        .def("append", &ai_eval::supervision::AuditChain::append)
        .def("verify_integrity", &ai_eval::supervision::AuditChain::verify_integrity)
        .def("to_json", &ai_eval::supervision::AuditChain::to_json)
        .def_property_readonly("size", &ai_eval::supervision::AuditChain::size);

    py::enum_<ai_eval::supervision::RiskClass>(m, "RiskClass")
        .value("UNACCEPTABLE", ai_eval::supervision::RiskClass::UNACCEPTABLE)
        .value("HIGH", ai_eval::supervision::RiskClass::HIGH)
        .value("LIMITED", ai_eval::supervision::RiskClass::LIMITED)
        .value("MINIMAL", ai_eval::supervision::RiskClass::MINIMAL);

    py::class_<ai_eval::supervision::ComplianceReport>(m, "ComplianceReport")
        .def(py::init<>())
        .def_readwrite("risk_class", &ai_eval::supervision::ComplianceReport::risk_class)
        .def_readwrite("rgpd_compliant", &ai_eval::supervision::ComplianceReport::rgpd_compliant)
        .def_readwrite("issues", &ai_eval::supervision::ComplianceReport::issues)
        .def_readwrite("explanation", &ai_eval::supervision::ComplianceReport::explanation);

    py::class_<ai_eval::supervision::ComplianceChecker>(m, "ComplianceChecker")
        .def(py::init<>())
        .def("check", &ai_eval::supervision::ComplianceChecker::check)
        .def_static("classify_risk", &ai_eval::supervision::ComplianceChecker::classify_risk)
        .def_static("contains_pii", &ai_eval::supervision::ComplianceChecker::contains_pii);

    py::enum_<ai_eval::supervision::MetaState>(m, "MetaState")
        .value("CONFIDENT", ai_eval::supervision::MetaState::CONFIDENT)
        .value("UNCERTAIN", ai_eval::supervision::MetaState::UNCERTAIN)
        .value("DONT_KNOW", ai_eval::supervision::MetaState::DONT_KNOW);

    py::class_<ai_eval::supervision::MetaReport>(m, "MetaReport")
        .def(py::init<>())
        .def_readwrite("state", &ai_eval::supervision::MetaReport::state)
        .def_readwrite("self_confidence", &ai_eval::supervision::MetaReport::self_confidence)
        .def_readwrite("should_escalate", &ai_eval::supervision::MetaReport::should_escalate)
        .def_readwrite("reason", &ai_eval::supervision::MetaReport::reason);

    py::class_<ai_eval::supervision::MetaCognition>(m, "MetaCognition")
        .def(py::init<double, double>(), py::arg("dont_know_threshold") = 0.3,
             py::arg("escalate_threshold") = 0.6)
        .def("assess", &ai_eval::supervision::MetaCognition::assess)
        .def("dont_know", &ai_eval::supervision::MetaCognition::dont_know);

    // ========== M6: Data & Golden Datasets ==========
    py::class_<ai_eval::data::GoldenEntry>(m, "GoldenEntry")
        .def(py::init<>())
        .def_readwrite("id", &ai_eval::data::GoldenEntry::id)
        .def_readwrite("domain", &ai_eval::data::GoldenEntry::domain)
        .def_readwrite("question", &ai_eval::data::GoldenEntry::question)
        .def_readwrite("expected_answer", &ai_eval::data::GoldenEntry::expected_answer)
        .def_readwrite("context", &ai_eval::data::GoldenEntry::context)
        .def_readwrite("tags", &ai_eval::data::GoldenEntry::tags)
        .def_readwrite("difficulty", &ai_eval::data::GoldenEntry::difficulty);

    py::class_<ai_eval::data::GoldenDataset>(m, "GoldenDataset")
        .def(py::init<>())
        .def("load", &ai_eval::data::GoldenDataset::load)
        .def("get", &ai_eval::data::GoldenDataset::get, py::return_value_policy::reference)
        .def("filter_by_domain", &ai_eval::data::GoldenDataset::filter_by_domain)
        .def("filter_by_difficulty", &ai_eval::data::GoldenDataset::filter_by_difficulty)
        .def_property_readonly("content_hash", &ai_eval::data::GoldenDataset::content_hash)
        .def_property_readonly("version", &ai_eval::data::GoldenDataset::version)
        .def_property_readonly("entries", &ai_eval::data::GoldenDataset::entries);

    py::class_<ai_eval::data::Template>(m, "Template")
        .def(py::init<>())
        .def_readwrite("domain", &ai_eval::data::Template::domain)
        .def_readwrite("question_patterns", &ai_eval::data::Template::question_patterns)
        .def_readwrite("difficulty", &ai_eval::data::Template::difficulty);

    py::class_<ai_eval::data::TestCaseGenerator>(m, "TestCaseGenerator")
        .def(py::init<unsigned>(), py::arg("seed") = 42)
        .def("add_template", &ai_eval::data::TestCaseGenerator::add_template)
        .def("generate", &ai_eval::data::TestCaseGenerator::generate, py::arg("count"),
             py::arg("domain") = "");

    py::class_<ai_eval::data::ValidationRule>(m, "ValidationRule")
        .def(py::init<>())
        .def_readwrite("name", &ai_eval::data::ValidationRule::name);

    py::class_<ai_eval::data::ValidationResult>(m, "ValidationResult")
        .def(py::init<>())
        .def_readwrite("valid", &ai_eval::data::ValidationResult::valid)
        .def_readwrite("errors", &ai_eval::data::ValidationResult::errors);

    py::class_<ai_eval::data::DataValidator>(m, "DataValidator")
        .def(py::init<>())
        .def("add_rule", &ai_eval::data::DataValidator::add_rule)
        .def("validate", &ai_eval::data::DataValidator::validate)
        .def_static("non_empty", &ai_eval::data::DataValidator::non_empty)
        .def_static("is_number", &ai_eval::data::DataValidator::is_number)
        .def_static("positive_number", &ai_eval::data::DataValidator::positive_number)
        .def_static("max_length", &ai_eval::data::DataValidator::max_length);

    py::class_<ai_eval::data::LineageNode>(m, "LineageNode")
        .def(py::init<>())
        .def_readwrite("id", &ai_eval::data::LineageNode::id)
        .def_readwrite("source", &ai_eval::data::LineageNode::source)
        .def_readwrite("transformation", &ai_eval::data::LineageNode::transformation)
        .def_readwrite("timestamp", &ai_eval::data::LineageNode::timestamp)
        .def_readwrite("parent_id", &ai_eval::data::LineageNode::parent_id);

    py::class_<ai_eval::data::DataLineage>(m, "DataLineage")
        .def(py::init<>())
        .def("add_node", &ai_eval::data::DataLineage::add_node)
        .def("trace", &ai_eval::data::DataLineage::trace)
        .def("to_json", &ai_eval::data::DataLineage::to_json)
        .def_property_readonly("size", &ai_eval::data::DataLineage::size);

    // ========== M7: Reporting & Export ==========
    py::enum_<ai_eval::reporting::Format>(m, "ReportFormat")
        .value("JSON", ai_eval::reporting::Format::JSON)
        .value("MARKDOWN", ai_eval::reporting::Format::MARKDOWN)
        .value("HTML", ai_eval::reporting::Format::HTML)
        .value("TEXT", ai_eval::reporting::Format::TEXT);

    py::class_<ai_eval::reporting::ReportSection>(m, "ReportSection")
        .def(py::init<>())
        .def_readwrite("title", &ai_eval::reporting::ReportSection::title)
        .def_readwrite("content", &ai_eval::reporting::ReportSection::content)
        .def("add_metric", &ai_eval::reporting::ReportSection::add_metric)
        .def_property_readonly(
            "metrics", [](const ai_eval::reporting::ReportSection &s) { return s.metrics; });

    py::class_<ai_eval::reporting::TemplateEngine>(m, "TemplateEngine")
        .def(py::init<>())
        .def("set", &ai_eval::reporting::TemplateEngine::set)
        .def("render", &ai_eval::reporting::TemplateEngine::render)
        .def("clear", &ai_eval::reporting::TemplateEngine::clear)
        .def_property_readonly("variable_count",
                               &ai_eval::reporting::TemplateEngine::variable_count);

    py::class_<ai_eval::reporting::ReportBuilder>(m, "ReportBuilder")
        .def(py::init<>())
        .def("set_title", &ai_eval::reporting::ReportBuilder::set_title)
        .def("set_author", &ai_eval::reporting::ReportBuilder::set_author)
        .def("set_version", &ai_eval::reporting::ReportBuilder::set_version)
        .def("add_section", &ai_eval::reporting::ReportBuilder::add_section)
        .def("to_json", &ai_eval::reporting::ReportBuilder::to_json)
        .def("to_markdown", &ai_eval::reporting::ReportBuilder::to_markdown)
        .def("to_html", &ai_eval::reporting::ReportBuilder::to_html)
        .def_property_readonly("section_count", &ai_eval::reporting::ReportBuilder::section_count);

    py::class_<ai_eval::reporting::AuditExport>(m, "AuditExport")
        .def(py::init<>())
        .def_readwrite("format", &ai_eval::reporting::AuditExport::format)
        .def_readwrite("content", &ai_eval::reporting::AuditExport::content)
        .def_readwrite("entry_count", &ai_eval::reporting::AuditExport::entry_count)
        .def_readwrite("integrity_hash", &ai_eval::reporting::AuditExport::integrity_hash);

    py::class_<ai_eval::reporting::AuditExporter>(m, "AuditExporter")
        .def_static("export_chain", &ai_eval::reporting::AuditExporter::export_chain)
        .def_static("export_log", &ai_eval::reporting::AuditExporter::export_log);

    py::class_<ai_eval::reporting::ComplianceReportData>(m, "ComplianceReportData")
        .def(py::init<>())
        .def_readwrite("system_name", &ai_eval::reporting::ComplianceReportData::system_name)
        .def_readwrite("use_case", &ai_eval::reporting::ComplianceReportData::use_case)
        .def_readwrite("risk_class", &ai_eval::reporting::ComplianceReportData::risk_class)
        .def_readwrite("rgpd_compliant", &ai_eval::reporting::ComplianceReportData::rgpd_compliant)
        .def_readwrite("issues", &ai_eval::reporting::ComplianceReportData::issues)
        .def_readwrite("generated_at", &ai_eval::reporting::ComplianceReportData::generated_at);

    py::class_<ai_eval::reporting::ComplianceReportGenerator>(m, "ComplianceReportGenerator")
        .def_static("generate", &ai_eval::reporting::ComplianceReportGenerator::generate)
        .def_static("to_markdown", &ai_eval::reporting::ComplianceReportGenerator::to_markdown)
        .def_static("to_json", &ai_eval::reporting::ComplianceReportGenerator::to_json);

    py::class_<ai_eval::reporting::ModelCardData>(m, "ModelCardData")
        .def(py::init<>())
        .def_readwrite("model_name", &ai_eval::reporting::ModelCardData::model_name)
        .def_readwrite("model_version", &ai_eval::reporting::ModelCardData::model_version)
        .def_readwrite("provider", &ai_eval::reporting::ModelCardData::provider)
        .def_readwrite("description", &ai_eval::reporting::ModelCardData::description)
        .def_readwrite("intended_use", &ai_eval::reporting::ModelCardData::intended_use)
        .def_readwrite("limitations", &ai_eval::reporting::ModelCardData::limitations)
        .def_readwrite("metrics", &ai_eval::reporting::ModelCardData::metrics);

    py::class_<ai_eval::reporting::ModelCard>(m, "ModelCard")
        .def_static("to_markdown", &ai_eval::reporting::ModelCard::to_markdown)
        .def_static("to_json", &ai_eval::reporting::ModelCard::to_json);

    // ========== M9: MCP Provider Adapters ==========
    py::class_<ai_eval::mcp::TokenCounter>(m, "TokenCounter")
        .def_static("estimate_tokens", &ai_eval::mcp::TokenCounter::estimate_tokens)
        .def_static("count_tokens", &ai_eval::mcp::TokenCounter::count_tokens)
        .def_static("compute_cost", &ai_eval::mcp::TokenCounter::compute_cost);

    py::class_<ai_eval::mcp::RateLimiter>(m, "RateLimiter")
        .def(py::init<double>(), py::arg("requests_per_minute") = 60.0)
        .def("allow_request", &ai_eval::mcp::RateLimiter::allow_request)
        .def("reset", &ai_eval::mcp::RateLimiter::reset)
        .def("requests_in_window", &ai_eval::mcp::RateLimiter::requests_in_window);

    py::enum_<ai_eval::mcp::RoutingStrategy>(m, "RoutingStrategy")
        .value("COST", ai_eval::mcp::RoutingStrategy::COST)
        .value("QUALITY", ai_eval::mcp::RoutingStrategy::QUALITY)
        .value("LATENCY", ai_eval::mcp::RoutingStrategy::LATENCY)
        .value("BALANCED", ai_eval::mcp::RoutingStrategy::BALANCED);

    py::class_<ai_eval::mcp::RoutingDecision>(m, "RoutingDecision")
        .def(py::init<>())
        .def_readwrite("provider_name", &ai_eval::mcp::RoutingDecision::provider_name)
        .def_readwrite("strategy", &ai_eval::mcp::RoutingDecision::strategy)
        .def_readwrite("estimated_cost_eur", &ai_eval::mcp::RoutingDecision::estimated_cost_eur)
        .def_readwrite("estimated_latency_ms", &ai_eval::mcp::RoutingDecision::estimated_latency_ms)
        .def_readwrite("quality_score", &ai_eval::mcp::RoutingDecision::quality_score);

    py::class_<ai_eval::mcp::SmartRouter>(m, "SmartRouter")
        .def(py::init<>())
        .def("add_provider", &ai_eval::mcp::SmartRouter::add_provider)
        .def("route", &ai_eval::mcp::SmartRouter::route, py::arg("messages"),
             py::arg("strategy") = ai_eval::mcp::RoutingStrategy::BALANCED)
        .def_property_readonly("provider_count", &ai_eval::mcp::SmartRouter::provider_count);
}
