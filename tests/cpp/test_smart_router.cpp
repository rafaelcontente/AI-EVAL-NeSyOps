#include <memory>
#include <stdexcept>
#include <vector>
#include "core/mcp/provider.hpp"
#include "core/mcp/smart_router.hpp"
#include <gtest/gtest.h>

using namespace ai_eval::mcp;

TEST(SmartRouter, RouteWithOneProvider) {
    SmartRouter router;
    router.add_provider(std::make_shared<MockProvider>("ok", 100.0));
    std::vector<Message> msgs = {{"user", "hello"}};
    auto decision = router.route(msgs, RoutingStrategy::COST);
    EXPECT_EQ(decision.provider_name, "mock");
}

TEST(SmartRouter, RouteWithMultipleProviders) {
    SmartRouter router;
    router.add_provider(std::make_shared<MockProvider>("a", 100.0));
    router.add_provider(std::make_shared<MockProvider>("b", 200.0));
    std::vector<Message> msgs = {{"user", "hello"}};
    auto decision = router.route(msgs, RoutingStrategy::LATENCY);
    // MockProvider com latency 100 deve ganhar em LATENCY
    EXPECT_EQ(decision.provider_name, "mock");
    EXPECT_EQ(decision.strategy, RoutingStrategy::LATENCY);
}

TEST(SmartRouter, EmptyProvidersThrows) {
    SmartRouter router;
    std::vector<Message> msgs = {{"user", "hello"}};
    EXPECT_THROW(router.route(msgs), std::runtime_error);
}

TEST(SmartRouter, AllStrategiesReturnProvider) {
    SmartRouter router;
    router.add_provider(std::make_shared<MockProvider>("x", 50.0));
    std::vector<Message> msgs = {{"user", "hi"}};
    for (auto strategy : {RoutingStrategy::COST, RoutingStrategy::QUALITY, RoutingStrategy::LATENCY,
                          RoutingStrategy::BALANCED}) {
        auto d = router.route(msgs, strategy);
        EXPECT_EQ(d.provider_name, "mock");
        EXPECT_EQ(d.strategy, strategy);
    }
}
