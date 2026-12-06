#pragma once
#include <string>
#include <string>

namespace ai_eval {
namespace supervision {

enum class MetaState { CONFIDENT, UNCERTAIN, DONT_KNOW };

struct MetaReport {
    MetaState state{MetaState::CONFIDENT};
    double self_confidence{0.0};
    bool should_escalate{false};
    std::string reason;
};

class MetaCognition {
  public:
    explicit MetaCognition(double dont_know_threshold = 0.3, double escalate_threshold = 0.6)
        : dont_know_threshold_(dont_know_threshold), escalate_threshold_(escalate_threshold) {}

    // Autoavaliação: decide se o sistema "sabe" ou não
    MetaReport assess(double neural_confidence, bool symbolic_consistent,
                      int rule_violations) const;

    // Deteta "don't know" — o sistema admite que não sabe
    bool dont_know(double neural_confidence) const;

  private:
    double dont_know_threshold_;
    double escalate_threshold_;
};

} // namespace supervision
} // namespace ai_eval
