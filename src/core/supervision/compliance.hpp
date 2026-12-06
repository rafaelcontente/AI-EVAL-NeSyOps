#pragma once
#include <string>
#include <vector>
#include <string>
#include <vector>

namespace ai_eval {
namespace supervision {

enum class RiskClass { UNACCEPTABLE, HIGH, LIMITED, MINIMAL };

struct ComplianceReport {
    RiskClass risk_class{RiskClass::MINIMAL};
    bool rgpd_compliant{true};
    std::vector<std::string> issues;
    std::string explanation;
};

class ComplianceChecker {
  public:
    static RiskClass classify_risk(const std::string &use_case);
    static bool contains_pii(const std::string &text);
    ComplianceReport check(const std::string &use_case, const std::string &payload) const;
};

} // namespace supervision
} // namespace ai_eval
