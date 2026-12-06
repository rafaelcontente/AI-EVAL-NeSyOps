#include <vector>
#include "core/symbolic/verify.hpp"
#include <gtest/gtest.h>

using namespace ai_eval::symbolic;

TEST(Confidence, ApproveHighScore) {
    ConfidenceAssessor a;
    auto r = a.assess({}, 0.95, true);
    EXPECT_EQ(r.decision, Decision::APPROVE);
    EXPECT_GE(r.confidence, 0.8);
}

TEST(Confidence, HardViolationRejects) {
    ConfidenceAssessor a;
    std::vector<Violation> v = {{"r1", "x", Severity::HARD, "exp"}};
    auto r = a.assess(v, 0.95, true);
    EXPECT_EQ(r.decision, Decision::REJECT);
}

TEST(Confidence, LowConfidenceEscalates) {
    ConfidenceAssessor a;
    std::vector<Violation> v = {{"r2", "x", Severity::SOFT, "exp"},
                                {"r3", "x", Severity::SOFT, "exp"}};
    auto r = a.assess(v, 0.5, true);
    EXPECT_TRUE(r.decision == Decision::ESCALATE || r.decision == Decision::FLAG);
    EXPECT_LT(r.confidence, 0.8);
}

TEST(Conformal, IntervalContainsPoint) {
    auto [lo, hi] = ConfidenceAssessor::conformal_interval(0.7, 0.2);
    EXPECT_LE(lo, 0.7);
    EXPECT_GE(hi, 0.7);
}
