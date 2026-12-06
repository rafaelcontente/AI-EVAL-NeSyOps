#include <string>
#include "core/supervision/kill_switch.hpp"
#include <gtest/gtest.h>

using namespace ai_eval::supervision;

TEST(KillSwitch, ArmedWhenHealthy) {
    KillSwitch ks;
    auto r = ks.evaluate(0.01, 0.01, 100.0, 100);
    EXPECT_EQ(r.state, KillState::ARMED);
}

TEST(KillSwitch, TriggeredOnHighErrorRate) {
    KillSwitch ks;
    auto r = ks.evaluate(0.5, 0.01, 100.0, 100);
    EXPECT_EQ(r.state, KillState::TRIGGERED);
    EXPECT_NE(r.reason.find("TRIGGERED"), std::string::npos);
}

TEST(KillSwitch, InsufficientSamples) {
    KillSwitch ks;
    auto r = ks.evaluate(0.9, 0.9, 99999.0, 3);
    EXPECT_EQ(r.state, KillState::ARMED);
    EXPECT_NE(r.reason.find("insuficientes"), std::string::npos);
}

TEST(KillSwitch, ManualOverride) {
    KillSwitch ks;
    ks.trigger_manual("teste");
    auto r = ks.evaluate(0.0, 0.0, 0.0, 100);
    EXPECT_EQ(r.state, KillState::MANUAL_OVERRIDE);
}
