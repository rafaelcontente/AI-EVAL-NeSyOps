#pragma once
#include <chrono>
#include <mutex>
#include <string>
#include <unordered_map>
#include <vector>
#include <chrono>
#include <mutex>
#include <string>
#include <unordered_map>

namespace ai_eval {
namespace mcp {

class RateLimiter {
  public:
    explicit RateLimiter(double requests_per_minute = 60.0);

    // Verifica se pode fazer request; devolve true se sim, false se rate-limited
    bool allow_request(const std::string &provider);

    // Reseta contadores
    void reset();

    // Estado atual
    size_t requests_in_window(const std::string &provider) const;

  private:
    double rpm_;
    mutable std::mutex mutex_;
    std::unordered_map<std::string, std::vector<std::chrono::steady_clock::time_point>> requests_;

    void cleanup_old_requests(const std::string &provider);
};

} // namespace mcp
} // namespace ai_eval
