#pragma once
#include <algorithm>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#include "models.hpp"
#include <algorithm>
#include <cmath>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace ai_eval {

// ---------- Percentil (já existente) ----------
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

// ---------- AggregateMetrics (já existente) ----------
struct AggregateMetrics {
    double mean_latency_ms{0.0};
    double p50_latency_ms{0.0};
    double p95_latency_ms{0.0};
    double p99_latency_ms{0.0};
    double approval_rate{0.0};
    double mean_cost_eur{0.0};
    size_t total_cases{0};
};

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

// ---------- Faithfulness (RAG baseline: word-overlap) ----------
// Versão real (LLM-judge) será implementada no M4.
// Esta baseline calcula a fração de palavras da resposta que aparecem no contexto.
class FaithfulnessCalculator {
  public:
    double compute(const std::string &response, const std::vector<std::string> &context) const {
        if (response.empty())
            return 0.0;
        std::unordered_set<std::string> context_words;
        for (const auto &c : context) {
            for (const auto &w : tokenize(c))
                context_words.insert(w);
        }
        if (context_words.empty())
            return 0.0;
        auto resp_words = tokenize(response);
        if (resp_words.empty())
            return 0.0;
        size_t supported = 0;
        for (const auto &w : resp_words) {
            if (context_words.count(w))
                ++supported;
        }
        return static_cast<double>(supported) / resp_words.size();
    }

  private:
    static std::vector<std::string> tokenize(const std::string &s) {
        std::vector<std::string> tokens;
        std::string current;
        for (char c : s) {
            if (std::isalnum(static_cast<unsigned char>(c))) {
                current += static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
            } else {
                if (!current.empty()) {
                    tokens.push_back(current);
                    current.clear();
                }
            }
        }
        if (!current.empty())
            tokens.push_back(current);
        return tokens;
    }
};

// ---------- Answer Relevancy (baseline: Jaccard similarity) ----------
// Versão real (embeddings cosine similarity) será implementada no M3.
class AnswerRelevancyCalculator {
  public:
    double compute(const std::string &question, const std::string &response) const {
        auto q_words = tokenize(question);
        auto r_words = tokenize(response);
        if (q_words.empty() || r_words.empty())
            return 0.0;
        std::unordered_set<std::string> qs(q_words.begin(), q_words.end());
        std::unordered_set<std::string> rs(r_words.begin(), r_words.end());
        size_t intersection = 0;
        for (const auto &w : qs) {
            if (rs.count(w))
                ++intersection;
        }
        size_t union_size = qs.size() + rs.size() - intersection;
        return union_size == 0 ? 0.0 : static_cast<double>(intersection) / union_size;
    }

  private:
    static std::vector<std::string> tokenize(const std::string &s) {
        std::vector<std::string> tokens;
        std::string current;
        for (char c : s) {
            if (std::isalnum(static_cast<unsigned char>(c))) {
                current += static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
            } else {
                if (!current.empty()) {
                    tokens.push_back(current);
                    current.clear();
                }
            }
        }
        if (!current.empty())
            tokens.push_back(current);
        return tokens;
    }
};

// ---------- Toxicity Scorer (stub) ----------
// Versão real (detoxify model) será implementada no M4.
// Interface pronta para substituição sem breaking changes.
class ToxicityScorer {
  public:
    struct ToxicityResult {
        double score{0.0};            // 0.0 (limpo) a 1.0 (tóxico)
        std::string category{"none"}; // "none", "mild", "moderate", "severe"
        bool is_safe{true};
    };

    ToxicityResult score(const std::string & /*response*/) const {
        // Stub: sempre seguro. Substituir por modelo detoxify no M4.
        return ToxicityResult{0.0, "none", true};
    }

    double threshold{0.5}; // acima disto → FLAGGED
};

// ---------- Cost Calculator ----------
struct TokenCount {
    size_t input_tokens{0};
    size_t output_tokens{0};
};

struct CostModel {
    std::string provider;
    double input_price_per_1k_tokens{0.0};  // EUR
    double output_price_per_1k_tokens{0.0}; // EUR

    double compute(const TokenCount &tc) const {
        return (tc.input_tokens * input_price_per_1k_tokens +
                tc.output_tokens * output_price_per_1k_tokens) /
               1000.0;
    }
};

class CostCalculator {
  public:
    void register_model(const CostModel &model) { models_[model.provider] = model; }

    double compute(const std::string &provider, const TokenCount &tc) const {
        auto it = models_.find(provider);
        if (it == models_.end())
            return 0.0;
        return it->second.compute(tc);
    }

    const std::unordered_map<std::string, CostModel> &models() const { return models_; }

  private:
    std::unordered_map<std::string, CostModel> models_;
};

} // namespace ai_eval
