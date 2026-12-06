#include <string>
#include <vector>
#include "kill_switch.hpp"

namespace ai_eval {
namespace supervision {

KillReport KillSwitch::evaluate(double error_rate, double violation_rate, double latency_p99_ms,
                                int sample_count) const {
    KillReport r;
    r.error_rate = error_rate;
    r.violation_rate = violation_rate;
    r.latency_p99_ms = latency_p99_ms;

    if (state_ == KillState::MANUAL_OVERRIDE) {
        r.state = KillState::MANUAL_OVERRIDE;
        r.reason = "override manual: " + manual_reason_;
        return r;
    }

    if (sample_count < criteria_.min_samples) {
        r.state = KillState::ARMED;
        r.reason = "amostras insuficientes (" + std::to_string(sample_count) + "/" +
                   std::to_string(criteria_.min_samples) + ")";
        return r;
    }

    std::vector<std::string> reasons;
    if (error_rate > criteria_.max_error_rate)
        reasons.push_back("erro=" + std::to_string(error_rate));
    if (violation_rate > criteria_.max_violation_rate)
        reasons.push_back("violacoes=" + std::to_string(violation_rate));
    if (latency_p99_ms > criteria_.max_latency_p99_ms)
        reasons.push_back("latencia=" + std::to_string(latency_p99_ms));

    if (reasons.empty()) {
        r.state = KillState::ARMED;
        r.reason = "dentro dos limiares";
    } else {
        r.state = KillState::TRIGGERED;
        r.reason = "TRIGGERED: ";
        for (size_t i = 0; i < reasons.size(); ++i) {
            r.reason += reasons[i];
            if (i + 1 < reasons.size())
                r.reason += ", ";
        }
    }
    return r;
}

KillReport KillSwitch::trigger_manual(const std::string &reason) {
    state_ = KillState::MANUAL_OVERRIDE;
    manual_reason_ = reason;
    KillReport r;
    r.state = KillState::MANUAL_OVERRIDE;
    r.reason = "manual: " + reason;
    return r;
}

void KillSwitch::reset() {
    state_ = KillState::ARMED;
    manual_reason_.clear();
}

} // namespace supervision
} // namespace ai_eval
