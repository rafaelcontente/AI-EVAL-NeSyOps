#include "meta_cognition.hpp"

namespace ai_eval {
namespace supervision {

bool MetaCognition::dont_know(double neural_confidence) const {
    return neural_confidence < dont_know_threshold_;
}

MetaReport MetaCognition::assess(double neural_confidence, bool symbolic_consistent,
                                 int rule_violations) const {
    MetaReport r;
    r.self_confidence = neural_confidence;

    if (dont_know(neural_confidence)) {
        r.state = MetaState::DONT_KNOW;
        r.should_escalate = true;
        r.reason = "confiança neuronal abaixo do limiar (" + std::to_string(neural_confidence) +
                   " < " + std::to_string(dont_know_threshold_) + ")";
        return r;
    }

    if (!symbolic_consistent || rule_violations > 0) {
        r.state = MetaState::UNCERTAIN;
        r.should_escalate = neural_confidence < escalate_threshold_;
        r.reason = "inconsistência simbólica ou " + std::to_string(rule_violations) + " violações";
        return r;
    }

    r.state = MetaState::CONFIDENT;
    r.should_escalate = false;
    r.reason = "confiança alta e consistente";
    return r;
}

} // namespace supervision
} // namespace ai_eval
