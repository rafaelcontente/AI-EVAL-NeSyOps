#include "smart_router.hpp"
#include <limits>
#include <memory>
#include <stdexcept>
#include <vector>

namespace ai_eval {
namespace mcp {

void SmartRouter::add_provider(std::shared_ptr<ProviderAdapter> provider) {
    providers_.push_back(std::move(provider));
}

double SmartRouter::estimate_cost(const ProviderAdapter &provider,
                                  const std::vector<Message> &messages) const {
    size_t total_tokens = 0;
    for (const auto &msg : messages) {
        total_tokens += msg.content.size() / 4;
    }
    return (total_tokens * provider.cost_per_1k_input_tokens()) / 1000.0;
}

double SmartRouter::estimate_latency(const ProviderAdapter &provider) const {
    // Estimativa baseada no nome (em produção: histórico real)
    if (provider.name() == "google")
        return 200.0;
    if (provider.name() == "anthropic")
        return 500.0;
    if (provider.name() == "openai")
        return 300.0;
    return 400.0;
}

double SmartRouter::estimate_quality(const ProviderAdapter &provider) const {
    // Estimativa baseada no nome (em produção: benchmarks reais)
    if (provider.name() == "openai")
        return 0.95;
    if (provider.name() == "anthropic")
        return 0.93;
    if (provider.name() == "google")
        return 0.90;
    return 0.85;
}

RoutingDecision SmartRouter::route(const std::vector<Message> &messages,
                                   RoutingStrategy strategy) const {
    if (providers_.empty()) {
        throw std::runtime_error("No providers available");
    }

    RoutingDecision best;
    best.provider_name = providers_[0]->name();
    double best_score = -std::numeric_limits<double>::max();

    for (const auto &provider : providers_) {
        double cost = estimate_cost(*provider, messages);
        double latency = estimate_latency(*provider);
        double quality = estimate_quality(*provider);

        double score = 0.0;
        switch (strategy) {
        case RoutingStrategy::COST:
            score = -cost;
            break;
        case RoutingStrategy::QUALITY:
            score = quality;
            break;
        case RoutingStrategy::LATENCY:
            score = -latency;
            break;
        case RoutingStrategy::BALANCED:
            score = quality * 0.5 - cost * 0.3 - (latency / 1000.0) * 0.2;
            break;
        }

        if (score > best_score) {
            best_score = score;
            best.provider_name = provider->name();
            best.strategy = strategy;
            best.estimated_cost_eur = cost;
            best.estimated_latency_ms = latency;
            best.quality_score = quality;
        }
    }

    return best;
}

} // namespace mcp
} // namespace ai_eval
