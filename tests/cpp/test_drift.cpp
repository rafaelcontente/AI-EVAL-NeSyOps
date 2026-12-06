#include "core/supervision/drift.hpp"
#include <gtest/gtest.h>
#include <string>
#include <vector>

using namespace ai_eval::supervision;

TEST(DriftDetector, StableWhenSameAsBaseline) {
    DriftDetector d(0.1, 0.2);
    std::vector<std::vector<double>> base = {{1.0, 0.0}, {0.0, 1.0}};
    std::vector<double> vals = {10.0, 20.0};
    d.set_baseline(base, vals);
    auto r = d.detect(base, vals);
    EXPECT_EQ(r.status, DriftStatus::STABLE);
    EXPECT_LT(r.embedding_drift, 0.01);
}

TEST(DriftDetector, CriticalOnLargeDrift) {
    DriftDetector d(0.1, 0.2);
    std::vector<std::vector<double>> base = {{1.0, 0.0}};
    std::vector<double> vals = {10.0};
    d.set_baseline(base, vals);
    std::vector<std::vector<double>> new_emb = {{-1.0, 0.0}}; // oposto
    std::vector<double> new_vals = {100.0};                   // 10x maior
    auto r = d.detect(new_emb, new_vals);
    EXPECT_EQ(r.status, DriftStatus::CRITICAL);
}

TEST(DriftDetector, NoBaselineReturnsStable) {
    DriftDetector d;
    auto r = d.detect({{1.0}}, {1.0});
    EXPECT_EQ(r.status, DriftStatus::STABLE);
    EXPECT_NE(r.explanation.find("sem baseline"), std::string::npos);
}
