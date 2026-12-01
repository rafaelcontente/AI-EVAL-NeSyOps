#include "core/mcp/rate_limiter.hpp"
#include <gtest/gtest.h>

using namespace ai_eval::mcp;

TEST(RateLimiter, AllowFirstRequest) {
    RateLimiter limiter(10.0);
    EXPECT_TRUE(limiter.allow_request("openai"));
}

TEST(RateLimiter, BlockAfterLimit) {
    RateLimiter limiter(2.0);
    EXPECT_TRUE(limiter.allow_request("openai"));
    EXPECT_TRUE(limiter.allow_request("openai"));
    EXPECT_FALSE(limiter.allow_request("openai"));
}

TEST(RateLimiter, RequestsInWindow) {
    RateLimiter limiter(10.0);
    limiter.allow_request("openai");
    limiter.allow_request("openai");
    EXPECT_EQ(limiter.requests_in_window("openai"), 2u);
}

TEST(RateLimiter, Reset) {
    RateLimiter limiter(2.0);
    limiter.allow_request("openai");
    limiter.allow_request("openai");
    limiter.reset();
    EXPECT_EQ(limiter.requests_in_window("openai"), 0u);
    EXPECT_TRUE(limiter.allow_request("openai"));
}
