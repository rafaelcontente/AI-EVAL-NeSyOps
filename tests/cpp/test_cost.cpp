#include "core/metrics.hpp"
#include <gtest/gtest.h>

using namespace ai_eval;

TEST(CostCalculator, RegisterAndCompute) {
    CostCalculator calc;
    CostModel gpt4;
    gpt4.provider = "gpt-4";
    gpt4.input_price_per_1k_tokens = 0.03;
    gpt4.output_price_per_1k_tokens = 0.06;
    calc.register_model(gpt4);

    TokenCount tc{1000, 500};
    double cost = calc.compute("gpt-4", tc);
    EXPECT_NEAR(cost, 0.06, 1e-6);
}

TEST(CostCalculator, UnknownProvider) {
    CostCalculator calc;
    TokenCount tc{100, 100};
    EXPECT_DOUBLE_EQ(calc.compute("unknown", tc), 0.0);
}

TEST(CostCalculator, ZeroTokens) {
    CostCalculator calc;
    CostModel m;
    m.provider = "test";
    m.input_price_per_1k_tokens = 1.0;
    m.output_price_per_1k_tokens = 2.0;
    calc.register_model(m);

    TokenCount tc{0, 0};
    EXPECT_DOUBLE_EQ(calc.compute("test", tc), 0.0);
}

TEST(CostCalculator, MultipleProviders) {
    CostCalculator calc;
    CostModel openai, anthropic;
    openai.provider = "openai";
    openai.input_price_per_1k_tokens = 0.01;
    openai.output_price_per_1k_tokens = 0.02;
    anthropic.provider = "anthropic";
    anthropic.input_price_per_1k_tokens = 0.008;
    anthropic.output_price_per_1k_tokens = 0.024;
    calc.register_model(openai);
    calc.register_model(anthropic);

    TokenCount tc{1000, 1000};
    EXPECT_NEAR(calc.compute("openai", tc), 0.03, 1e-6);
    EXPECT_NEAR(calc.compute("anthropic", tc), 0.032, 1e-6);
}
