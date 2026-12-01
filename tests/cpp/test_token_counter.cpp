#include "core/mcp/token_counter.hpp"
#include <gtest/gtest.h>

using namespace ai_eval::mcp;

TEST(TokenCounter, EstimateTokens) {
    size_t tokens = TokenCounter::estimate_tokens("Hello world");
    EXPECT_GT(tokens, 0u);
}

TEST(TokenCounter, CountTokensByProvider) {
    size_t openai = TokenCounter::count_tokens("test", "openai");
    size_t anthropic = TokenCounter::count_tokens("test", "anthropic");
    size_t google = TokenCounter::count_tokens("test", "google");
    EXPECT_GT(openai, 0u);
    EXPECT_EQ(openai, anthropic);
    EXPECT_EQ(openai, google);
}

TEST(TokenCounter, ComputeCost) {
    double cost = TokenCounter::compute_cost(1000, 500, 0.01, 0.02);
    EXPECT_NEAR(cost, 0.02, 1e-6);
}

TEST(TokenCounter, ZeroTokens) {
    double cost = TokenCounter::compute_cost(0, 0, 0.01, 0.02);
    EXPECT_DOUBLE_EQ(cost, 0.0);
}
