#pragma once
#include <string>
#include <vector>
#include "../supervision/audit_chain.hpp"
#include "../supervision/compliance.hpp"
#include <string>

namespace ai_eval {
namespace reporting {

struct ComplianceReportData {
    std::string system_name;
    std::string use_case;
    supervision::RiskClass risk_class{supervision::RiskClass::MINIMAL};
    bool rgpd_compliant{true};
    std::vector<std::string> issues;
    std::string audit_chain_hash;
    std::string generated_at;
    std::string explanation;
};

class ComplianceReportGenerator {
  public:
    static ComplianceReportData generate(const std::string &system_name,
                                         const std::string &use_case,
                                         const std::string &payload_sample,
                                         const supervision::AuditChain &chain);

    // Gera relatório em Markdown
    static std::string to_markdown(const ComplianceReportData &data);

    // Gera relatório em JSON
    static std::string to_json(const ComplianceReportData &data);
};

} // namespace reporting
} // namespace ai_eval
