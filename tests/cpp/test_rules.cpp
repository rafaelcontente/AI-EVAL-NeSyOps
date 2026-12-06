#include <string>
#include "core/symbolic/rules.hpp"
#include <gtest/gtest.h>

using namespace ai_eval::symbolic;

static FactStore make_store() {
    return {{"area", "120"}, {"rooms", "4"}, {"price", "300000"}};
}

TEST(RuleEngine, PassingRuleNoViolation) {
    RuleEngine eng;
    Rule r;
    r.id = "r1";
    r.description = "T4 tem >=3 quartos";
    r.conditions = {{"rooms", Op::EQ, {"4"}}};
    r.conclusion_key = "rooms";
    r.conclusion_value = "4";
    eng.add_rule(r);
    EXPECT_TRUE(eng.check(make_store()).empty());
}

TEST(RuleEngine, HardViolationDetected) {
    RuleEngine eng;
    Rule r;
    r.id = "r2";
    r.description = "preco deve ser positivo";
    r.conditions = {{"price", Op::EXISTS, {}}};
    r.conclusion_key = "price_positive";
    r.conclusion_value = "yes";
    r.severity = Severity::HARD;
    eng.add_rule(r);
    auto v = eng.check(make_store()); // price existe mas price_positive ausente
    ASSERT_EQ(v.size(), 1u);
    EXPECT_EQ(v[0].severity, Severity::HARD);
    EXPECT_NE(v[0].explanation.find("price_positive"), std::string::npos);
}

TEST(RuleEngine, InOperatorWorks) {
    RuleEngine eng;
    Rule r;
    r.id = "r3";
    r.description = "tipologia valida";
    r.conditions = {{"rooms", Op::IN, {"1", "2", "3", "4"}}};
    r.conclusion_key = "valid";
    r.conclusion_value = "yes";
    eng.add_rule(r);
    FactStore store = {{"rooms", "5"}}; // fora do IN -> regra não dispara
    EXPECT_TRUE(eng.check(store).empty());
    store["rooms"] = "3"; // dispara -> conclusão ausente -> violação
    EXPECT_EQ(eng.check(store).size(), 1u);
}

TEST(RuleEngine, NotExistsCondition) {
    RuleEngine eng;
    Rule r;
    r.id = "r4";
    r.description = "se nao tem area, deve ter aviso";
    r.conditions = {{"area", Op::NOT_EXISTS, {}}};
    r.conclusion_key = "warning";
    r.conclusion_value = "missing_area";
    eng.add_rule(r);
    FactStore store = {{"price", "100"}}; // sem area -> dispara
    EXPECT_EQ(eng.check(store).size(), 1u);
    store["area"] = "50"; // com area -> nao dispara
    EXPECT_TRUE(eng.check(store).empty());
}
