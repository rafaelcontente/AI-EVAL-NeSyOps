#include "core/reporting/compliance_report.hpp"
#include <gtest/gtest.h>
#include <string>

using namespace ai_eval::reporting;
using namespace ai_eval::supervision;

TEST(ComplianceReport, MinimalRiskGenerated) {
    AuditChain chain;
    chain.append("p1", "APPROVE");
    auto data =
        ComplianceReportGenerator::generate("AI-EVAL", "ai_evaluation", "texto normal", chain);
    EXPECT_EQ(data.system_name, "AI-EVAL");
    EXPECT_EQ(data.risk_class, RiskClass::MINIMAL);
    EXPECT_TRUE(data.rgpd_compliant);
    EXPECT_FALSE(data.generated_at.empty());
}

TEST(ComplianceReport, HighRiskDetected) {
    AuditChain chain;
    chain.append("p1", "APPROVE");
    auto data = ComplianceReportGenerator::generate("CreditAI", "credit_scoring", "texto", chain);
    EXPECT_EQ(data.risk_class, RiskClass::HIGH);
    EXPECT_GE(data.issues.size(), 1u);
}

TEST(ComplianceReport, MarkdownAndJsonOutputs) {
    AuditChain chain;
    chain.append("p1", "APPROVE");
    auto data = ComplianceReportGenerator::generate("Test", "chatbot", "texto", chain);
    auto md = ComplianceReportGenerator::to_markdown(data);
    auto json = ComplianceReportGenerator::to_json(data);
    EXPECT_NE(md.find("Compliance Report"), std::string::npos);
    EXPECT_NE(json.find("Test"), std::string::npos);
}
