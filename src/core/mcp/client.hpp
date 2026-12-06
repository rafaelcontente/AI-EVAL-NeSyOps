#pragma once
#include <memory>
#include <mutex>
#include <string>
#include <unordered_map>
#include <vector>
#include <memory>
#include <mutex>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

namespace ai_eval {
namespace mcp {

class ProviderAdapter;

enum class ConnectionStatus { IDLE, CONNECTING, ACTIVE, ERROR, DISCONNECTED };

struct MCPConfig {
    std::string provider_name;
    std::string endpoint;
    std::string api_key;
    double timeout_s{30.0};
    int max_retries{2};
    double rate_limit_rpm{100.0};
};

struct MCPConnection {
    std::string id;
    MCPConfig config;
    ConnectionStatus status{ConnectionStatus::IDLE};
    int active_requests{0};
    double last_used_ms{0.0};
};

class MCPClientManager {
  public:
    MCPClientManager() = default;

    void register_provider(const MCPConfig &config);
    std::shared_ptr<MCPConnection> get_connection(const std::string &provider_name);
    void release_connection(const std::string &connection_id);
    std::vector<std::shared_ptr<MCPConnection>>
    list_connections(const std::string &provider_name) const;
    size_t total_connections() const;
    size_t active_connections() const;

  private:
    mutable std::mutex mutex_;
    std::unordered_map<std::string, std::vector<std::shared_ptr<MCPConnection>>> providers_;
    std::unordered_map<std::string, size_t> round_robin_index_;
};

} // namespace mcp
} // namespace ai_eval
