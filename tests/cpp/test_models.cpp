#include "core/models.hpp"
#include <gtest/gtest.h>

using namespace ai_eval;

TEST(TestCaseModel, MinimalConstruction) {
    TestCase tc{"t1", "math", "2+2?", {}, std::nullopt, {}};
    EXPECT_EQ(tc.id, "t1");
    EXPECT_TRUE(tc.context.empty());
    EXPECT_FALSE(tc.expected_answer.has_value());
}

TEST(TestCaseModel, WithExpectedAnswer) {
    TestCase tc{"t2", "geo", "capital PT?", {}, "lisboa", {}};
    ASSERT_TRUE(tc.expected_answer.has_value());
    EXPECT_EQ(tc.expected_answer.value(), "lisboa");
}

TEST(EvalResult, DefaultVerdictIsFlagged) {
    EvalResult r;
    EXPECT_EQ(r.verdict, Verdict::FLAGGED);
    EXPECT_TRUE(r.audit_id.empty());
}
