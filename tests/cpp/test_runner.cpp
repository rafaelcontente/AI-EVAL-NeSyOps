#include "core/runner.hpp"
#include <gtest/gtest.h>
#include <stdexcept>
#include <string>

using namespace ai_eval;

TEST(Runner, SuccessApproved) {
    TestRunner r([](const std::string &) { return "4"; }, "mock");
    TestCase tc;
    tc.id = "g1";
    tc.domain = "math";
    tc.question = "2+2?";
    tc.expected_answer = "4";
    auto res = r.run_case(tc);
    EXPECT_EQ(res.verdict, Verdict::APPROVED);
    EXPECT_EQ(res.response, "4");
    EXPECT_GE(res.latency_ms, 0.0);
    EXPECT_FALSE(res.audit_id.empty());
}

TEST(Runner, RetryThenSucceed) {
    int calls = 0;
    TestRunner r(
        [&](const std::string &) -> std::string {
            if (++calls == 1)
                throw std::runtime_error("flaky");
            return "ok";
        },
        "mock", 2);
    TestCase tc;
    tc.id = "g2";
    tc.domain = "d";
    tc.question = "q";
    tc.expected_answer = "ok";
    auto res = r.run_case(tc);
    EXPECT_EQ(calls, 2);
    EXPECT_EQ(res.verdict, Verdict::APPROVED);
}

TEST(Runner, AllFailuresRejected) {
    TestRunner r([](const std::string &) -> std::string { throw std::runtime_error("dead"); },
                 "mock", 1);
    TestCase tc;
    tc.id = "g3";
    tc.domain = "d";
    tc.question = "q";
    auto res = r.run_case(tc);
    EXPECT_EQ(res.verdict, Verdict::REJECTED);
    EXPECT_TRUE(res.response.empty());
}
