#pragma once
#include <string>
#include <vector>
#include "ontology.hpp"
#include "rules.hpp"
#include <vector>

namespace ai_eval {
namespace symbolic {

enum class Decision { APPROVE, FLAG, ESCALATE, REJECT };

struct VerifyResult {
    bool ontologically_valid{true};
    std::vector<Violation> violations;
    double confidence{0.0};
    Decision decision{Decision::FLAG};
    std::string reason;
};

// Assessor de confiança: agrega métricas neurais + resultado simbólico
class ConfidenceAssessor {
  public:
    double hard_violation_penalty{0.5}; // REJECT se violação HARD
    double soft_violation_penalty{0.1};
    double approve_threshold{0.8};
    double escalate_threshold{0.5};

    VerifyResult assess(const std::vector<Violation> &violations,
                        double neural_score, // ex: média de faithfulness/relevancy
                        bool ontologically_valid, const std::string & /*context*/ = "") const;

    // Conformal stub: intervalo de confiança a partir da incerteza
    static std::pair<double, double> conformal_interval(double point, double uncertainty,
                                                        double alpha = 0.05);
};

} // namespace symbolic
} // namespace ai_eval
