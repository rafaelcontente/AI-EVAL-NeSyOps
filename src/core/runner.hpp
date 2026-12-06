#pragma once
#include <functional>
#include <string>
#include <vector>
#include "audit.hpp"
#include "models.hpp"
#include <functional>
#include <future>

namespace ai_eval {

using ProviderFn = std::function<std::string(const std::string &prompt)>;

class TestRunner {
  public:
    TestRunner(ProviderFn provider, std::string provider_name = "mock", int max_retries = 2,
               double timeout_s = 30.0);

    EvalResult run_case(const TestCase &tc);

    // Batch paralelo
    std::vector<EvalResult> run_batch(const std::vector<TestCase> &cases);

    const AuditLog &audit_log() const { return audit_; }

  private:
    ProviderFn provider_;
    std::string provider_name_;
    int max_retries_;
    [[maybe_unused]] double timeout_s_; // usado no M3 (asio timeout)
    AuditLog audit_;

    std::string build_prompt(const TestCase &tc) const;
    std::vector<MetricValue> compute_metrics(const TestCase &tc, const std::string &response);
    Verdict decide_verdict(const std::vector<MetricValue> &metrics);
};

} // namespace ai_eval
