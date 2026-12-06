#include "verify.hpp"
#include <algorithm>
#include <string>
#include <vector>

namespace ai_eval {
namespace symbolic {

VerifyResult ConfidenceAssessor::assess(const std::vector<Violation> &violations,
                                        double neural_score, bool ontologically_valid,
                                        const std::string &) const {
    VerifyResult r;
    r.ontologically_valid = ontologically_valid;
    r.violations = violations;

    double conf = neural_score;
    if (!ontologically_valid)
        conf *= 0.5; // violação ontológica penaliza fortemente
    for (const auto &v : violations) {
        conf -= (v.severity == Severity::HARD ? hard_violation_penalty : soft_violation_penalty);
    }
    conf = std::max(0.0, std::min(1.0, conf));
    r.confidence = conf;

    bool has_hard = std::any_of(violations.begin(), violations.end(),
                                [](const Violation &v) { return v.severity == Severity::HARD; });

    if (!ontologically_valid || has_hard) {
        r.decision = Decision::REJECT;
        r.reason = "violação HARD ou ontológica";
    } else if (conf >= approve_threshold) {
        r.decision = Decision::APPROVE;
        r.reason = "confiança acima do limiar";
    } else if (conf >= escalate_threshold) {
        r.decision = Decision::FLAG;
        r.reason = "confiança intermédia — revisão recomendada";
    } else {
        r.decision = Decision::ESCALATE;
        r.reason = "confiança baixa — escalar para humano";
    }
    return r;
}

std::pair<double, double> ConfidenceAssessor::conformal_interval(double point, double uncertainty,
                                                                 double alpha) {
    // Stub: largura proporcional à incerteza e ao nível de significância
    double width = uncertainty * (1.0 - alpha) * 2.0;
    return {point - width, point + width};
}

} // namespace symbolic
} // namespace ai_eval
