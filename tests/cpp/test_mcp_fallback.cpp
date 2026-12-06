#include <memory>
#include <stdexcept>
#include <string>
#include <vector>
#include "core/mcp/fallback.hpp"
#include <gtest/gtest.h>

using namespace ai_eval::mcp;

class FailingProvider : public ProviderAdapter {
  public:
    std::string name() const override { return "failing"; }
    ProviderResponse complete(const std::vector<Message> &) override {
        throw std::runtime_error("simulated failure");
    }
    double cost_per_1k_input_tokens() const override { return 0.0; }
    double cost_per_1k_output_tokens() const override { return 0.0; }
};

TEST(FallbackHandler, SingleProviderSuccess) {
    FallbackHandler handler;
    handler.add_provider(std::make_shared<MockProvider>("ok", 10.0));
    std::vector<Message> msgs = {{"user", "hello"}};
    auto resp = handler.complete_with_fallback(msgs);
    EXPECT_EQ(resp.content, "ok");
}

TEST(FallbackHandler, FallbackToSecond) {
    FallbackHandler handler;
    handler.add_provider(std::make_shared<FailingProvider>());
    handler.add_provider(std::make_shared<MockProvider>("fallback ok", 20.0));
    std::vector<Message> msgs = {{"user", "hello"}};
    auto resp = handler.complete_with_fallback(msgs);
    EXPECT_EQ(resp.content, "fallback ok");
}

TEST(FallbackHandler, AllFailThrows) {
    FallbackHandler handler;
    handler.add_provider(std::make_shared<FailingProvider>());
    handler.add_provider(std::make_shared<FailingProvider>());
    std::vector<Message> msgs = {{"user", "hello"}};
    EXPECT_THROW(handler.complete_with_fallback(msgs), std::runtime_error);
}

TEST(FallbackHandler, ProviderCount) {
    FallbackHandler handler;
    handler.add_provider(std::make_shared<MockProvider>());
    handler.add_provider(std::make_shared<MockProvider>());
    EXPECT_EQ(handler.provider_count(), 2u);
}
