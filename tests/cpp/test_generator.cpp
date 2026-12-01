#include "core/data/generator.hpp"
#include <gtest/gtest.h>

using namespace ai_eval::data;

TEST(Generator, GenerateDeterministic) {
    TestCaseGenerator gen(42);
    Template t;
    t.domain = "math";
    t.question_patterns = {"Quanto é {a}+{b}?"};
    gen.add_template(t);
    auto a = gen.generate(5, "math");
    auto b = gen.generate(5, "math");
    EXPECT_EQ(a.size(), 5u);
    EXPECT_EQ(a, b);
}

TEST(Generator, FilterByDomain) {
    TestCaseGenerator gen(42);
    Template t1;
    t1.domain = "math";
    t1.question_patterns = {"Q1"};
    Template t2;
    t2.domain = "geo";
    t2.question_patterns = {"Q2"};
    gen.add_template(t1);
    gen.add_template(t2);
    auto math = gen.generate(10, "math");
    EXPECT_EQ(math.size(), 10u);
    for (const auto &[q, _] : math)
        EXPECT_EQ(q, "Q1");
}

TEST(Generator, EmptyWhenNoTemplates) {
    TestCaseGenerator gen(42);
    auto r = gen.generate(5);
    EXPECT_TRUE(r.empty());
}

TEST(Generator, MultipleTemplates) {
    TestCaseGenerator gen(42);
    Template t;
    t.domain = "math";
    t.question_patterns = {"Quanto é {a}+{b}?"};
    gen.add_template(t);
    auto r = gen.generate(3, "math");
    EXPECT_EQ(r.size(), 3u);
    for (const auto &[q, exp] : r) {
        EXPECT_FALSE(q.empty());
        EXPECT_FALSE(exp.empty());
    }
}
