#pragma once
#include <string>
#include <string>
#include <vector>

namespace ai_eval {
namespace supervision {

enum class KillState { ARMED, TRIGGERED, MANUAL_OVERRIDE };

struct KillCriteria {
    double max_error_rate{0.1};        // 10% de erros → trigger
    double max_violation_rate{0.05};   // 5% de violações → trigger
    double max_latency_p99_ms{5000.0}; // 5s p99 → trigger
    int min_samples{10};               // amostras mínimas antes de avaliar
};

struct KillReport {
    KillState state{KillState::ARMED};
    std::string reason;
    double error_rate{0.0};
    double violation_rate{0.0};
    double latency_p99_ms{0.0};
};

class KillSwitch {
  public:
    explicit KillSwitch(const KillCriteria &criteria = KillCriteria{}) : criteria_(criteria) {}

    // Avalia métricas e decide se dispara
    KillReport evaluate(double error_rate, double violation_rate, double latency_p99_ms,
                        int sample_count) const;

    // Disparo manual
    KillReport trigger_manual(const std::string &reason);

    // Reset
    void reset();

    const KillCriteria &criteria() const { return criteria_; }

  private:
    KillCriteria criteria_;
    KillState state_{KillState::ARMED};
    std::string manual_reason_;
};

} // namespace supervision
} // namespace ai_eval
