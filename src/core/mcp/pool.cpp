#include <memory>
#include <mutex>
#include "pool.hpp"

namespace ai_eval {
namespace mcp {

void ConnectionPool::initialize(const MCPConfig &config) {
    std::lock_guard<std::mutex> lock(mutex_);
    for (size_t i = 0; i < pool_size_; ++i) {
        auto conn = std::make_shared<MCPConnection>();
        conn->id = config.provider_name + "_pool_" + std::to_string(i);
        conn->config = config;
        conn->status = ConnectionStatus::IDLE;
        available_.push(conn);
        all_connections_.push_back(conn);
    }
}

std::shared_ptr<MCPConnection> ConnectionPool::acquire() {
    std::unique_lock<std::mutex> lock(mutex_);
    cv_.wait(lock, [this] { return !available_.empty(); });
    auto conn = available_.front();
    available_.pop();
    conn->status = ConnectionStatus::ACTIVE;
    return conn;
}

void ConnectionPool::release(std::shared_ptr<MCPConnection> conn) {
    std::lock_guard<std::mutex> lock(mutex_);
    conn->status = ConnectionStatus::IDLE;
    conn->active_requests = 0;
    available_.push(conn);
    cv_.notify_one();
}

size_t ConnectionPool::available() const {
    std::lock_guard<std::mutex> lock(mutex_);
    return available_.size();
}

size_t ConnectionPool::in_use() const {
    std::lock_guard<std::mutex> lock(mutex_);
    return pool_size_ - available_.size();
}

} // namespace mcp
} // namespace ai_eval
