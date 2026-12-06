#include <algorithm>
#include <chrono>
#include <string>
#include <vector>
#include "runner.hpp"
#include <algorithm>
#include <chrono>
#include <stdexcept>

namespace ai_eval {

TestRunner::TestRunner(ProviderFn provider, std::string provider_name, int max_retries,
                       double timeout_s)
    : provider_(std::move(provider)), provider_name_(std::move(provider_name)),
      max_retries_(max_retries), timeout_s_(timeout_s) {}

std::string TestRunner::build_prompt(const TestCase &tc) const {
    std::string ctx = tc.context.empty() ? "(sem contexto)" : [&]() {
        std::string s;
        for (const auto &c : tc.context)
            s += c + "\n";
        return s;
    }();
    return "Pergunta: " + tc.question + "\nContexto:\n" + ctx;
}

std::vector<MetricValue> TestRunner::compute_metrics(const TestCase &tc,
                                                     const std::string &response) {
    std::vector<MetricValue> m;
    if (tc.expected_answer.has_value()) {
        auto normalize = [](std::string s) {
            auto start = s.find_first_not_of(" \t\n\r");
            auto end = s.find_last_not_of(" \t\n\r");
            if (start == std::string::npos)
                return std::string{};
            s = s.substr(start, end - start + 1);
            std::transform(s.begin(), s.end(), s.begin(), ::tolower);
            return s;
        };
        double em = (normalize(response) == normalize(tc.expected_answer.value())) ? 1.0 : 0.0;
        m.push_back({"exact_match", em, true});
    }
    m.push_back({"response_length", static_cast<double>(response.size()), false});
    return m;
}

Verdict TestRunner::decide_verdict(const std::vector<MetricValue> &metrics) {
    for (const auto &m : metrics) {
        if (m.name == "exact_match" && m.value < 0.5)
            return Verdict::FLAGGED;
    }
    return Verdict::APPROVED;
}

EvalResult TestRunner::run_case(const TestCase &tc) {
    EvalResult res;
    res.test_id = tc.id;
    res.provider = provider_name_;

    std::string prompt = build_prompt(tc);
    std::string response;
    bool success = false;

    auto start = std::chrono::steady_clock::now();
    for (int attempt = 0; attempt <= max_retries_; ++attempt) {
        try {
            // Chamada síncrona direta (timeout real será adicionado no M3 com asio)
            response = provider_(prompt);
            success = true;
            break;
        } catch (const std::exception &) {
            // retry na próxima iteração
        }
    }
    auto end = std::chrono::steady_clock::now();
    res.latency_ms = std::chrono::duration<double, std::milli>(end - start).count();

    if (success) {
        res.response = response;
        res.metrics = compute_metrics(tc, response);
        res.verdict = decide_verdict(res.metrics);
    } else {
        res.verdict = Verdict::REJECTED;
    }

    res.audit_id = audit_.record(tc.id, prompt, res.response, "rules:v1");
    return res;
}

std::vector<EvalResult> TestRunner::run_batch(const std::vector<TestCase> &cases) {
    std::vector<EvalResult> results;
    results.reserve(cases.size());
    for (const auto &c : cases)
        results.push_back(run_case(c));
    return results;
}

} // namespace ai_eval
