#include "core/metrics.hpp"
#include <gtest/gtest.h>

using namespace ai_eval;

TEST(Faithfulness, FullySupported) {
    FaithfulnessCalculator calc;
    double score = calc.compute("lisboa é a capital", {"lisboa portugal capital"});
    EXPECT_GT(score, 0.5);
}

TEST(Faithfulness, NotSupported) {
    FaithfulnessCalculator calc;
    double score = calc.compute("paris é a capital", {"lisboa portugal"});
    EXPECT_LT(score, 0.3);
}

TEST(Faithfulness, EmptyContext) {
    FaithfulnessCalculator calc;
    double score = calc.compute("qualquer coisa", {});
    EXPECT_DOUBLE_EQ(score, 0.0);
}

TEST(Faithfulness, EmptyResponse) {
    FaithfulnessCalculator calc;
    double score = calc.compute("", {"contexto"});
    EXPECT_DOUBLE_EQ(score, 0.0);
}

TEST(AnswerRelevancy, HighOverlap) {
    AnswerRelevancyCalculator calc;
    double score = calc.compute("capital de portugal", "lisboa é a capital de portugal");
    EXPECT_GT(score, 0.3);
}

TEST(AnswerRelevancy, NoOverlap) {
    AnswerRelevancyCalculator calc;
    double score = calc.compute("receita de bolo", "o carro tem 4 rodas");
    EXPECT_DOUBLE_EQ(score, 0.0);
}

TEST(AnswerRelevancy, EmptyInputs) {
    AnswerRelevancyCalculator calc;
    EXPECT_DOUBLE_EQ(calc.compute("", "resposta"), 0.0);
    EXPECT_DOUBLE_EQ(calc.compute("pergunta", ""), 0.0);
}

TEST(ToxicityStub, AlwaysSafe) {
    ToxicityScorer scorer;
    auto result = scorer.score("isto é um teste inofensivo");
    EXPECT_TRUE(result.is_safe);
    EXPECT_DOUBLE_EQ(result.score, 0.0);
    EXPECT_EQ(result.category, "none");
}

TEST(ToxicityStub, InterfaceStable) {
    ToxicityScorer scorer;
    scorer.threshold = 0.7;
    auto result = scorer.score("qualquer texto");
    EXPECT_TRUE(result.is_safe);
    EXPECT_EQ(scorer.threshold, 0.7);
}
