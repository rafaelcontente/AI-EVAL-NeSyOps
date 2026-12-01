#include "core/supervision/compliance.hpp"
#include <gtest/gtest.h>

using namespace ai_eval::supervision;

TEST(Compliance, MinimalRiskForEval) {
    EXPECT_EQ(ComplianceChecker::classify_risk("ai_evaluation"), RiskClass::MINIMAL);
}

TEST(Compliance, HighRiskForCredit) {
    EXPECT_EQ(ComplianceChecker::classify_risk("credit_scoring"), RiskClass::HIGH);
}

TEST(Compliance, UnacceptableForSocialScoring) {
    EXPECT_EQ(ComplianceChecker::classify_risk("social_scoring_system"), RiskClass::UNACCEPTABLE);
}

TEST(Compliance, PiiDetectedInEmail) {
    EXPECT_TRUE(ComplianceChecker::contains_pii("contacto: user@example.com"));
    EXPECT_FALSE(ComplianceChecker::contains_pii("isto é um texto normal sem PII"));
}

TEST(Compliance, FullReport) {
    ComplianceChecker c;
    auto r = c.check("credit_scoring", "user@example.com");
    EXPECT_EQ(r.risk_class, RiskClass::HIGH);
    EXPECT_FALSE(r.rgpd_compliant);
    EXPECT_GE(r.issues.size(), 2u);
}
