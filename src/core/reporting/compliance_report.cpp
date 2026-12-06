#include <chrono>
#include <sstream>
#include <string>
#include "compliance_report.hpp"
#include <ctime>
#include <iomanip>
#include <sstream>

namespace ai_eval {
namespace reporting {

ComplianceReportData ComplianceReportGenerator::generate(const std::string &system_name,
                                                         const std::string &use_case,
                                                         const std::string &payload_sample,
                                                         const supervision::AuditChain &chain) {

    ComplianceReportData d;
    d.system_name = system_name;
    d.use_case = use_case;

    supervision::ComplianceChecker checker;
    auto check = checker.check(use_case, payload_sample);
    d.risk_class = check.risk_class;
    d.rgpd_compliant = check.rgpd_compliant;
    d.issues = check.issues;
    d.explanation = check.explanation;

    if (chain.size() > 0) {
        // Hash da última entrada como resumo da cadeia
        d.audit_chain_hash = chain.entries().back().current_hash;
    }

    auto now = std::chrono::system_clock::now();
    auto t = std::chrono::system_clock::to_time_t(now);
    std::ostringstream oss;
    oss << std::put_time(std::gmtime(&t), "%Y-%m-%dT%H:%M:%SZ");
    d.generated_at = oss.str();

    return d;
}

std::string ComplianceReportGenerator::to_markdown(const ComplianceReportData &d) {
    std::ostringstream oss;
    oss << "# Compliance Report: " << d.system_name << "\n\n";
    oss << "**Generated:** " << d.generated_at << "\n\n";
    oss << "## Risk Classification\n\n";
    oss << "- **Use case:** " << d.use_case << "\n";
    oss << "- **Risk class:** " << static_cast<int>(d.risk_class) << "\n";
    oss << "- **RGPD compliant:** " << (d.rgpd_compliant ? "Yes" : "No") << "\n\n";
    if (!d.issues.empty()) {
        oss << "## Issues\n\n";
        for (const auto &issue : d.issues) {
            oss << "- " << issue << "\n";
        }
        oss << "\n";
    }
    oss << "## Audit Chain\n\n";
    oss << "- **Final hash:** " << d.audit_chain_hash << "\n";
    oss << "- **Explanation:** " << d.explanation << "\n";
    return oss.str();
}

std::string ComplianceReportGenerator::to_json(const ComplianceReportData &d) {
    std::ostringstream oss;
    oss << "{\n";
    oss << "  \"system_name\": \"" << d.system_name << "\",\n";
    oss << "  \"use_case\": \"" << d.use_case << "\",\n";
    oss << "  \"risk_class\": " << static_cast<int>(d.risk_class) << ",\n";
    oss << "  \"rgpd_compliant\": " << (d.rgpd_compliant ? "true" : "false") << ",\n";
    oss << "  \"generated_at\": \"" << d.generated_at << "\",\n";
    oss << "  \"audit_chain_hash\": \"" << d.audit_chain_hash << "\",\n";
    oss << "  \"explanation\": \"" << d.explanation << "\",\n";
    oss << "  \"issues\": [";
    for (size_t i = 0; i < d.issues.size(); ++i) {
        if (i > 0)
            oss << ", ";
        oss << "\"" << d.issues[i] << "\"";
    }
    oss << "]\n}";
    return oss.str();
}

} // namespace reporting
} // namespace ai_eval
