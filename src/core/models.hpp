#pragma once
#include <chrono>
#include <optional>
#include <string>
#include <vector>
#include <chrono>
#include <cstdint>
#include <optional>
#include <string>
#include <vector>

namespace ai_eval {

enum class Verdict : uint8_t { APPROVED = 0, FLAGGED = 1, REJECTED = 2 };

struct TestCase {
    std::string id;
    std::string domain;
    std::string question;
    std::vector<std::string> context;
    std::optional<std::string> expected_answer;
    std::vector<std::string> tags;
};

struct MetricValue {
    std::string name;
    double value{0.0};
    bool higher_is_better{true};
};

struct EvalResult {
    std::string test_id;
    std::string provider;
    std::string response;
    std::vector<MetricValue> metrics;
    Verdict verdict{Verdict::FLAGGED};
    std::optional<double> confidence;
    double latency_ms{0.0};
    double cost_eur{0.0};
    std::string audit_id;
    std::chrono::system_clock::time_point timestamp{std::chrono::system_clock::now()};
};

} // namespace ai_eval
