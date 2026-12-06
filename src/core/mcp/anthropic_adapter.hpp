#pragma once
#include <string>
#include <vector>
#include "config.hpp"
#include "provider.hpp"
#include <string>

namespace ai_eval {
namespace mcp {

class AnthropicAdapter : public ProviderAdapter {
  public:
    explicit AnthropicAdapter(const ProviderConfig &config);

    std::string name() const override { return "anthropic"; }
    ProviderResponse complete(const std::vector<Message> &messages) override;
    double cost_per_1k_input_tokens() const override { return config_.cost_per_1k_input; }
    double cost_per_1k_output_tokens() const override { return config_.cost_per_1k_output; }

  private:
    ProviderConfig config_;
    std::string build_payload(const std::vector<Message> &messages) const;
    ProviderResponse parse_response(const std::string &json) const;
};

} // namespace mcp
} // namespace ai_eval
