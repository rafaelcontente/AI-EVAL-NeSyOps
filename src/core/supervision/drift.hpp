#pragma once
#include <string>
#include <vector>
#include <cmath>
#include <numeric>
#include <string>
#include <vector>

namespace ai_eval {
namespace supervision {

enum class DriftStatus { STABLE, WARNING, CRITICAL };

struct DriftReport {
    DriftStatus status{DriftStatus::STABLE};
    double embedding_drift{0.0}; // distância entre centroides
    double data_drift{0.0};      // diferença de médias
    std::string explanation;
};

class DriftDetector {
  public:
    explicit DriftDetector(double embedding_threshold = 0.1, double data_threshold = 0.2)
        : embedding_threshold_(embedding_threshold), data_threshold_(data_threshold) {}

    // Define o baseline de referência (centroides e médias)
    void set_baseline(const std::vector<std::vector<double>> &embeddings,
                      const std::vector<double> &values);

    // Avalia drift contra o baseline
    DriftReport detect(const std::vector<std::vector<double>> &new_embeddings,
                       const std::vector<double> &new_values) const;

    // Reseta o baseline
    void reset();

  private:
    std::vector<double> baseline_centroid_;
    double baseline_mean_{0.0};
    bool has_baseline_{false};
    double embedding_threshold_;
    double data_threshold_;

    static std::vector<double> compute_centroid(const std::vector<std::vector<double>> &embeddings);
    static double cosine_distance(const std::vector<double> &a, const std::vector<double> &b);
    static double compute_mean(const std::vector<double> &values);
};

} // namespace supervision
} // namespace ai_eval
