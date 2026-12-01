#include "core/supervision/meta_cognition.hpp"
#include <gtest/gtest.h>

using namespace ai_eval::supervision;

TEST(MetaCognition, ConfidentWhenHighAndConsistent) {
    MetaCognition mc;
    auto r = mc.assess(0.95, true, 0);
    EXPECT_EQ(r.state, MetaState::CONFIDENT);
    EXPECT_FALSE(r.should_escalate);
}

TEST(MetaCognition, DontKnowWhenLowConfidence) {
    MetaCognition mc;
    auto r = mc.assess(0.1, true, 0);
    EXPECT_EQ(r.state, MetaState::DONT_KNOW);
    EXPECT_TRUE(r.should_escalate);
}

TEST(MetaCognition, UncertainOnSymbolicInconsistency) {
    MetaCognition mc;
    auto r = mc.assess(0.8, false, 0);
    EXPECT_EQ(r.state, MetaState::UNCERTAIN);
}

TEST(MetaCognition, EscalateOnViolations) {
    MetaCognition mc;
    auto r = mc.assess(0.7, true, 2);
    EXPECT_TRUE(r.should_escalate || r.state == MetaState::UNCERTAIN);
}
