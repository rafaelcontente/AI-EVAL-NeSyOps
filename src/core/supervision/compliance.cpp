#include "compliance.hpp"
#include <algorithm>
#include <string>

namespace ai_eval {
namespace supervision {

RiskClass ComplianceChecker::classify_risk(const std::string &use_case) {
    if (use_case.find("social_scoring") != std::string::npos ||
        use_case.find("manipulation") != std::string::npos)
        return RiskClass::UNACCEPTABLE;

    if (use_case.find("credit") != std::string::npos ||
        use_case.find("employment") != std::string::npos ||
        use_case.find("medical") != std::string::npos ||
        use_case.find("law_enforcement") != std::string::npos ||
        use_case.find("biometric") != std::string::npos)
        return RiskClass::HIGH;

    if (use_case.find("chatbot") != std::string::npos ||
        use_case.find("deepfake") != std::string::npos)
        return RiskClass::LIMITED;

    return RiskClass::MINIMAL;
}

bool ComplianceChecker::contains_pii(const std::string &text) {
    if (text.find('@') != std::string::npos && text.find('.') != std::string::npos)
        return true;
    for (size_t i = 0; i + 9 <= text.size(); ++i) {
        bool all_digits = true;
        for (size_t j = 0; j < 9; ++j) {
            if (!std::isdigit(static_cast<unsigned char>(text[i + j]))) {
                all_digits = false;
                break;
            }
        }
        if (all_digits)
            return true;
    }
    return false;
}

ComplianceReport ComplianceChecker::check(const std::string &use_case,
                                          const std::string &payload) const {
    ComplianceReport r;
    r.risk_class = classify_risk(use_case);
    r.rgpd_compliant = !contains_pii(payload);

    if (r.risk_class == RiskClass::UNACCEPTABLE)
        r.issues.push_back("caso de uso inaceitável segundo AI Act Art. 5");
    if (r.risk_class == RiskClass::HIGH)
        r.issues.push_back("alto risco — requer conformidade reforçada");
    if (!r.rgpd_compliant)
        r.issues.push_back("PII detetado no payload — violação RGPD");

    r.explanation = "risk=" + std::to_string(static_cast<int>(r.risk_class)) +
                    " rgpd=" + (r.rgpd_compliant ? "ok" : "fail");
    return r;
}

} // namespace supervision
} // namespace ai_eval
