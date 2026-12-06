#include "core/reporting/model_card.hpp"
#include <gtest/gtest.h>
#include <string>

using namespace ai_eval::reporting;

TEST(ModelCard, MarkdownOutput) {
    ModelCardData d;
    d.model_name = "GPT-4";
    d.model_version = "1.0";
    d.provider = "OpenAI";
    d.description = "Large language model";
    d.intended_use = "General purpose";
    d.limitations.push_back("May hallucinate");
    d.metrics.push_back({"accuracy", "0.95"});
    auto md = ModelCard::to_markdown(d);
    EXPECT_NE(md.find("GPT-4"), std::string::npos);
    EXPECT_NE(md.find("May hallucinate"), std::string::npos);
    EXPECT_NE(md.find("accuracy"), std::string::npos);
}

TEST(ModelCard, JsonOutput) {
    ModelCardData d;
    d.model_name = "Test";
    d.model_version = "1.0";
    d.provider = "TestProvider";
    d.description = "Desc";
    d.intended_use = "Use";
    auto json = ModelCard::to_json(d);
    EXPECT_NE(json.find("Test"), std::string::npos);
    EXPECT_NE(json.find("TestProvider"), std::string::npos);
}

TEST(ModelCard, EmptyListsHandled) {
    ModelCardData d;
    d.model_name = "Empty";
    d.model_version = "1.0";
    d.provider = "P";
    d.description = "D";
    d.intended_use = "U";
    auto json = ModelCard::to_json(d);
    EXPECT_NE(json.find("\"limitations\": []"), std::string::npos);
    EXPECT_NE(json.find("\"metrics\": {}"), std::string::npos);
}
