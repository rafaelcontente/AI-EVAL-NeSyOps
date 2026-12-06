#include <chrono>
#include <memory>
#include <mutex>
#include <stdexcept>
#include <string>
#include <vector>
#include "client.hpp"
#include <algorithm>
#include <chrono>

namespace ai_eval {
namespace mcp {

void MCPClientManager::register_provider(const MCPConfig &config) {
    std::lock_guard<std::mutex> lock(mutex_);
    auto conn = std::make_shared<MCPConnection>();
    conn->id = config.provider_name + "_" + std::to_string(providers_[config.provider_name].size());
    conn->config = config;
    conn->status = ConnectionStatus::IDLE;
    providers_[config.provider_name].push_back(conn);
    round_robin_index_[config.provider_name] = 0;
}

std::shared_ptr<MCPConnection> MCPClientManager::get_connection(const std::string &provider_name) {
    std::lock_guard<std::mutex> lock(mutex_);
    auto it = providers_.find(provider_name);
    if (it == providers_.end() || it->second.empty()) {
        throw std::runtime_error("Provider not found: " + provider_name);
    }

    auto &connections = it->second;
    auto best =
        std::min_element(connections.begin(), connections.end(), [](const auto &a, const auto &b) {
            return a->active_requests < b->active_requests;
        });

    (*best)->active_requests++;
    (*best)->status = ConnectionStatus::ACTIVE;
    (*best)->last_used_ms = std::chrono::duration_cast<std::chrono::milliseconds>(
                                std::chrono::steady_clock::now().time_since_epoch())
                                .count();

    return *best;
}

void MCPClientManager::release_connection(const std::string &connection_id) {
    std::lock_guard<std::mutex> lock(mutex_);
    for (auto &[name, connections] : providers_) {
        for (auto &conn : connections) {
            if (conn->id == connection_id) {
                conn->active_requests = std::max(0, conn->active_requests - 1);
                conn->status =
                    conn->active_requests > 0 ? ConnectionStatus::ACTIVE : ConnectionStatus::IDLE;
                return;
            }
        }
    }
}

std::vector<std::shared_ptr<MCPConnection>>
MCPClientManager::list_connections(const std::string &provider_name) const {
    std::lock_guard<std::mutex> lock(mutex_);
    auto it = providers_.find(provider_name);
    if (it == providers_.end())
        return {};
    return it->second;
}

size_t MCPClientManager::total_connections() const {
    std::lock_guard<std::mutex> lock(mutex_);
    size_t total = 0;
    for (const auto &[name, connections] : providers_) {
        total += connections.size();
    }
    return total;
}

size_t MCPClientManager::active_connections() const {
    std::lock_guard<std::mutex> lock(mutex_);
    size_t active = 0;
    for (const auto &[name, connections] : providers_) {
        for (const auto &conn : connections) {
            if (conn->status == ConnectionStatus::ACTIVE)
                ++active;
        }
    }
    return active;
}

} // namespace mcp
} // namespace ai_eval
