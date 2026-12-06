#include <string>
#include <unordered_map>
#include "core/reporting/template.hpp"
#include <gtest/gtest.h>

using namespace ai_eval::reporting;

TEST(TemplateEngine, SimpleSubstitution) {
    TemplateEngine t;
    t.set("name", "Alice");
    t.set("role", "engineer");
    EXPECT_EQ(t.render("Hello {{name}}, you are {{role}}."), "Hello Alice, you are engineer.");
}

TEST(TemplateEngine, MissingPlaceholderUnchanged) {
    TemplateEngine t;
    t.set("x", "1");
    EXPECT_EQ(t.render("{{x}} and {{y}}"), "1 and {{y}}");
}

TEST(TemplateEngine, RenderWithContext) {
    TemplateEngine t;
    std::unordered_map<std::string, std::string> ctx = {{"a", "A"}, {"b", "B"}};
    EXPECT_EQ(t.render_with("{{a}}-{{b}}", ctx), "A-B");
}

TEST(TemplateEngine, ClearRemovesAll) {
    TemplateEngine t;
    t.set("x", "1");
    t.clear();
    EXPECT_EQ(t.variable_count(), 0u);
    EXPECT_EQ(t.render("{{x}}"), "{{x}}");
}
