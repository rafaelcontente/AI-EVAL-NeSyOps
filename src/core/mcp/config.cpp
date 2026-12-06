#include <stdexcept>
#include <string>
#include <stdexcept>
#include "config.hpp"
#include <cstdlib>

namespace ai_eval {
namespace mcp {

std::string ConfigManager::get_env(const std::string &key, const std::string &default_val) {
    const char *val = std::getenv(key.c_str());
    return val ? std::string(val) : default_val;
}

void ConfigManager::load_from_env() {
    // OpenAI
    std::string openai_key = get_env("OPENAI_API_KEY");
    if (!openai_key.empty()) {
        ProviderConfig cfg;
        cfg.name = "openai";
        cfg.api_key = openai_key;
        cfg.base_url = "https://api.openai.com/v1";
        cfg.timeout_s = 30.0;
        cfg.max_retries = 2;
        cfg.rate_limit_rpm = 60.0;
        cfg.cost_per_1k_input = 0.01; // GPT-3.5-turbo
        cfg.cost_per_1k_output = 0.02;
        providers_["openai"] = cfg;
    }

    // Anthropic
    std::string anthropic_key = get_env("ANTHROPIC_API_KEY");
    if (!anthropic_key.empty()) {
        ProviderConfig cfg;
        cfg.name = "anthropic";
        cfg.api_key = anthropic_key;
        cfg.base_url = "https://api.anthropic.com";
        cfg.timeout_s = 30.0;
        cfg.max_retries = 2;
        cfg.rate_limit_rpm = 50.0;
        cfg.cost_per_1k_input = 0.008; // Claude 3 Haiku
        cfg.cost_per_1k_output = 0.024;
        providers_["anthropic"] = cfg;
    }

    // Google
    std::string google_key = get_env("GOOGLE_API_KEY");
    if (!google_key.empty()) {
        ProviderConfig cfg;
        cfg.name = "google";
        cfg.api_key = google_key;
        cfg.base_url = "https://generativelanguage.googleapis.com";
        cfg.timeout_s = 30.0;
        cfg.max_retries = 2;
        cfg.rate_limit_rpm = 60.0;
        cfg.cost_per_1k_input = 0.0005; // Gemini 1.5 Flash
        cfg.cost_per_1k_output = 0.0015;
        providers_["google"] = cfg;
    }
}

ProviderConfig ConfigManager::get_provider(const std::string &name) const {
    auto it = providers_.find(name);
    if (it == providers_.end()) {
        throw std::runtime_error("Provider not configured: " + name);
    }
    return it->second;
}

bool ConfigManager::has_provider(const std::string &name) const {
    return providers_.count(name) > 0;
}

} // namespace mcp
} // namespace ai_eval
