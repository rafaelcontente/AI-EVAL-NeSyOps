#include "rate_limiter.hpp"
#include <algorithm>
#include <chrono>
#include <mutex>
#include <string>

namespace ai_eval {
namespace mcp {

RateLimiter::RateLimiter(double requests_per_minute) : rpm_(requests_per_minute) {}

void RateLimiter::cleanup_old_requests(const std::string &provider) {
    auto now = std::chrono::steady_clock::now();
    auto window = std::chrono::seconds(60);
    auto &reqs = requests_[provider];
    reqs.erase(std::remove_if(reqs.begin(), reqs.end(),
                              [&](const std::chrono::steady_clock::time_point &t) {
                                  return (now - t) > window;
                              }),
               reqs.end());
}

bool RateLimiter::allow_request(const std::string &provider) {
    std::lock_guard<std::mutex> lock(mutex_);
    cleanup_old_requests(provider);
    auto &reqs = requests_[provider];
    if (reqs.size() >= static_cast<size_t>(rpm_)) {
        return false;
    }
    reqs.push_back(std::chrono::steady_clock::now());
    return true;
}

void RateLimiter::reset() {
    std::lock_guard<std::mutex> lock(mutex_);
    requests_.clear();
}

size_t RateLimiter::requests_in_window(const std::string &provider) const {
    std::lock_guard<std::mutex> lock(mutex_);
    auto it = requests_.find(provider);
    if (it == requests_.end())
        return 0;
    return it->second.size();
}

} // namespace mcp
} // namespace ai_eval
