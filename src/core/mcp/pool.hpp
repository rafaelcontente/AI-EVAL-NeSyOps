#pragma once
#include <condition_variable>
#include <memory>
#include <mutex>
#include <vector>
#include "client.hpp"
#include <condition_variable>
#include <queue>

namespace ai_eval {
namespace mcp {

class ConnectionPool {
  public:
    explicit ConnectionPool(size_t pool_size = 5) : pool_size_(pool_size) {}

    void initialize(const MCPConfig &config);
    std::shared_ptr<MCPConnection> acquire();
    void release(std::shared_ptr<MCPConnection> conn);
    size_t size() const { return pool_size_; }
    size_t available() const;
    size_t in_use() const;

  private:
    size_t pool_size_;
    std::queue<std::shared_ptr<MCPConnection>> available_;
    std::vector<std::shared_ptr<MCPConnection>> all_connections_;
    mutable std::mutex mutex_;
    std::condition_variable cv_;
};

} // namespace mcp
} // namespace ai_eval
