#include "core/data/validator.hpp"
#include <gtest/gtest.h>

using namespace ai_eval::data;

TEST(Validator, NonEmptyPass) {
    DataValidator v;
    v.add_rule(DataValidator::non_empty("name"));
    auto r = v.validate({{"name", "ok"}});
    EXPECT_TRUE(r.valid);
    EXPECT_TRUE(r.errors.empty());
}

TEST(Validator, NonEmptyFail) {
    DataValidator v;
    v.add_rule(DataValidator::non_empty("name"));
    auto r = v.validate({{"name", ""}});
    EXPECT_FALSE(r.valid);
    EXPECT_EQ(r.errors.size(), 1u);
}

TEST(Validator, IsNumberPassAndFail) {
    DataValidator v;
    v.add_rule(DataValidator::is_number("price"));
    EXPECT_TRUE(v.validate({{"price", "123"}}).valid);
    EXPECT_TRUE(v.validate({{"price", "3.14"}}).valid);
    EXPECT_TRUE(v.validate({{"price", "-5"}}).valid);
    EXPECT_FALSE(v.validate({{"price", "abc"}}).valid);
}

TEST(Validator, PositiveNumber) {
    DataValidator v;
    v.add_rule(DataValidator::positive_number("area"));
    EXPECT_TRUE(v.validate({{"area", "120"}}).valid);
    EXPECT_FALSE(v.validate({{"area", "0"}}).valid);
    EXPECT_FALSE(v.validate({{"area", "-10"}}).valid);
}

TEST(Validator, MaxLength) {
    DataValidator v;
    v.add_rule(DataValidator::max_length("name", 5));
    EXPECT_TRUE(v.validate({{"name", "abc"}}).valid);
    EXPECT_FALSE(v.validate({{"name", "abcdef"}}).valid);
}

TEST(Validator, MultipleRules) {
    DataValidator v;
    v.add_rule(DataValidator::non_empty("name"));
    v.add_rule(DataValidator::is_number("age"));
    auto r = v.validate({{"name", ""}, {"age", "abc"}});
    EXPECT_FALSE(r.valid);
    EXPECT_EQ(r.errors.size(), 2u);
}
