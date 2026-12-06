#pragma once
#include <string>
#include <vector>
#include <functional>
#include <optional>
#include <string>
#include <vector>

namespace ai_eval {
namespace mcp {

struct Message {
    std::string role;
    std::string content;
};

struct ProviderResponse {
    std::string content;
    std::string model;
    double latency_ms{0.0};
    size_t input_tokens{0};
    size_t output_tokens{0};
    double cost_eur{0.0};
};

class ProviderAdapter {
  public:
    virtual ~ProviderAdapter() = default;
    virtual std::string name() const = 0;
    virtual ProviderResponse complete(const std::vector<Message> &messages) = 0;
    virtual std::vector<double> embed([[maybe_unused]] const std::string &text) { return {}; }
    virtual double cost_per_1k_input_tokens() const = 0;
    virtual double cost_per_1k_output_tokens() const = 0;
};

class MockProvider : public ProviderAdapter {
  public:
    MockProvider(std::string response = "mock response", double latency_ms = 10.0)
        : response_(std::move(response)), latency_ms_(latency_ms) {}

    std::string name() const override { return "mock"; }

    ProviderResponse complete(const std::vector<Message> &) override {
        ProviderResponse resp;
        resp.content = response_;
        resp.model = "mock-model";
        resp.latency_ms = latency_ms_;
        resp.input_tokens = 10;
        resp.output_tokens = 5;
        resp.cost_eur = 0.001;
        return resp;
    }

    double cost_per_1k_input_tokens() const override { return 0.01; }
    double cost_per_1k_output_tokens() const override { return 0.02; }

  private:
    std::string response_;
    double latency_ms_;
};

} // namespace mcp
} // namespace ai_eval
