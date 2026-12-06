#pragma once
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>
#include "provider.hpp"
#include <memory>
#include <stdexcept>
#include <vector>

namespace ai_eval {
namespace mcp {

class FallbackHandler {
  public:
    void add_provider(std::shared_ptr<ProviderAdapter> provider) {
        providers_.push_back(std::move(provider));
    }

    ProviderResponse complete_with_fallback(const std::vector<Message> &messages) {
        std::vector<std::string> errors;
        for (auto &provider : providers_) {
            try {
                return provider->complete(messages);
            } catch (const std::exception &e) {
                errors.push_back(provider->name() + ": " + e.what());
            }
        }
        throw std::runtime_error("All providers failed: " + errors.front());
    }

    size_t provider_count() const { return providers_.size(); }

  private:
    std::vector<std::shared_ptr<ProviderAdapter>> providers_;
};

} // namespace mcp
} // namespace ai_eval
