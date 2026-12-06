#include "drift.hpp"
#include <algorithm>
#include <vector>

namespace ai_eval {
namespace supervision {

std::vector<double>
DriftDetector::compute_centroid(const std::vector<std::vector<double>> &embeddings) {
    if (embeddings.empty())
        return {};
    size_t dim = embeddings[0].size();
    std::vector<double> centroid(dim, 0.0);
    for (const auto &e : embeddings) {
        for (size_t i = 0; i < dim; ++i)
            centroid[i] += e[i];
    }
    for (size_t i = 0; i < dim; ++i)
        centroid[i] /= embeddings.size();
    return centroid;
}

double DriftDetector::cosine_distance(const std::vector<double> &a, const std::vector<double> &b) {
    if (a.size() != b.size() || a.empty())
        return 0.0;
    double dot = 0.0, na = 0.0, nb = 0.0;
    for (size_t i = 0; i < a.size(); ++i) {
        dot += a[i] * b[i];
        na += a[i] * a[i];
        nb += b[i] * b[i];
    }
    double denom = std::sqrt(na) * std::sqrt(nb);
    if (denom == 0.0)
        return 0.0;
    return 1.0 - (dot / denom);
}

double DriftDetector::compute_mean(const std::vector<double> &values) {
    if (values.empty())
        return 0.0;
    double s = 0.0;
    for (double v : values)
        s += v;
    return s / values.size();
}

void DriftDetector::set_baseline(const std::vector<std::vector<double>> &embeddings,
                                 const std::vector<double> &values) {
    baseline_centroid_ = compute_centroid(embeddings);
    baseline_mean_ = compute_mean(values);
    has_baseline_ = true;
}

DriftReport DriftDetector::detect(const std::vector<std::vector<double>> &new_embeddings,
                                  const std::vector<double> &new_values) const {
    DriftReport r;
    if (!has_baseline_) {
        r.explanation = "sem baseline definido";
        return r;
    }
    auto new_centroid = compute_centroid(new_embeddings);
    double new_mean = compute_mean(new_values);

    r.embedding_drift = cosine_distance(baseline_centroid_, new_centroid);
    r.data_drift = std::abs(new_mean - baseline_mean_) / (std::abs(baseline_mean_) + 1e-9);

    bool emb_warn = r.embedding_drift > embedding_threshold_;
    bool data_warn = r.data_drift > data_threshold_;

    if (emb_warn && data_warn) {
        r.status = DriftStatus::CRITICAL;
        r.explanation = "drift emb=" + std::to_string(r.embedding_drift) +
                        " + data=" + std::to_string(r.data_drift);
    } else if (emb_warn || data_warn) {
        r.status = DriftStatus::WARNING;
        r.explanation = emb_warn ? "embedding drift" : "data drift";
    } else {
        r.status = DriftStatus::STABLE;
        r.explanation = "dentro dos limiares";
    }
    return r;
}

void DriftDetector::reset() {
    baseline_centroid_.clear();
    baseline_mean_ = 0.0;
    has_baseline_ = false;
}

} // namespace supervision
} // namespace ai_eval
