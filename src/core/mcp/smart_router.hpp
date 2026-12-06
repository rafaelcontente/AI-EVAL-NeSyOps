#pragma once
#include <memory>
#include <string>
#include <vector>
#include "provider.hpp"
#include <memory>
#include <string>
#include <vector>

namespace ai_eval {
namespace mcp {

enum class RoutingStrategy { COST, QUALITY, LATENCY, BALANCED };

struct RoutingDecision {
    std::string provider_name;
    RoutingStrategy strategy;
    double estimated_cost_eur{0.0};
    double estimated_latency_ms{0.0};
    double quality_score{0.0};
};

class SmartRouter {
  public:
    void add_provider(std::shared_ptr<ProviderAdapter> provider);

    // Escolhe o melhor provider para o pedido
    RoutingDecision route(const std::vector<Message> &messages,
                          RoutingStrategy strategy = RoutingStrategy::BALANCED) const;

    size_t provider_count() const { return providers_.size(); }

  private:
    std::vector<std::shared_ptr<ProviderAdapter>> providers_;

    double estimate_cost(const ProviderAdapter &provider,
                         const std::vector<Message> &messages) const;
    double estimate_latency(const ProviderAdapter &provider) const;
    double estimate_quality(const ProviderAdapter &provider) const;
};

} // namespace mcp
} // namespace ai_eval
