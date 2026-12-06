#pragma once
#include <string>
#include <unordered_map>
#include <string>
#include <unordered_map>

namespace ai_eval {
namespace mcp {

struct ProviderConfig {
    std::string name;
    std::string api_key;
    std::string base_url;
    double timeout_s{30.0};
    int max_retries{2};
    double rate_limit_rpm{60.0}; // requests per minute
    double cost_per_1k_input{0.0};
    double cost_per_1k_output{0.0};
};

class ConfigManager {
  public:
    static ConfigManager &instance() {
        static ConfigManager inst;
        return inst;
    }

    void load_from_env();
    ProviderConfig get_provider(const std::string &name) const;
    bool has_provider(const std::string &name) const;

  private:
    ConfigManager() = default;
    std::unordered_map<std::string, ProviderConfig> providers_;

    static std::string get_env(const std::string &key, const std::string &default_val = "");
};

} // namespace mcp
} // namespace ai_eval
