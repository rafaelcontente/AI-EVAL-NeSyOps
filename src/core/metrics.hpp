#pragma once
#include "models.hpp"
#include <cmath>
#include <vector>

namespace ai_eval {

struct AggregateMetrics {
    double mean_latency_ms{0.0};
    double p50_latency_ms{0.0};
    double p95_latency_ms{0.0};
    double p99_latency_ms{0.0};
    double approval_rate{0.0};
    double mean_cost_eur{0.0};
    size_t total_cases{0};
};

// Calcula percentil em vetor ordenado
inline double percentile(std::vector<double> v, double p) {
    if (v.empty())
        return 0.0;
    std::sort(v.begin(), v.end());
    double k = (v.size() - 1) * (p / 100.0);
    size_t f = static_cast<size_t>(std::floor(k));
    size_t c = static_cast<size_t>(std::ceil(k));
    if (f == c)
        return v[f];
    return v[f] * (c - k) + v[c] * (k - f);
}

inline AggregateMetrics aggregate(const std::vector<EvalResult> &results) {
    AggregateMetrics a;
    if (results.empty())
        return a;
    std::vector<double> latencies;
    latencies.reserve(results.size());
    size_t approved = 0;
    double total_cost = 0.0;
    for (const auto &r : results) {
        latencies.push_back(r.latency_ms);
        if (r.verdict == Verdict::APPROVED)
            ++approved;
        total_cost += r.cost_eur;
    }
    a.total_cases = results.size();
    a.mean_latency_ms = [&]() {
        double s = 0;
        for (auto x : latencies)
            s += x;
        return s / latencies.size();
    }();
    a.p50_latency_ms = percentile(latencies, 50);
    a.p95_latency_ms = percentile(latencies, 95);
    a.p99_latency_ms = percentile(latencies, 99);
    a.approval_rate = static_cast<double>(approved) / results.size();
    a.mean_cost_eur = total_cost / results.size();
    return a;
}

} // namespace ai_eval
