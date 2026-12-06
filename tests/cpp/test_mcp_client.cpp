#include "core/mcp/client.hpp"
#include <cstdlib>
#include <gtest/gtest.h>
#include <stdexcept>
#include <string>

using namespace ai_eval::mcp;

TEST(MCPClientManager, RegisterProvider) {
    MCPClientManager manager;
    MCPConfig config;
    config.provider_name = "openai";
    config.endpoint = "https://api.openai.com";
    config.api_key = std::getenv("MCP_TEST_API_KEY") ? std::string(std::getenv("MCP_TEST_API_KEY"))
                                                     : std::string("test-key-local");
    manager.register_provider(config);
    EXPECT_EQ(manager.total_connections(), 1u);
}

TEST(MCPClientManager, GetConnection) {
    MCPClientManager manager;
    MCPConfig config;
    config.provider_name = "openai";
    manager.register_provider(config);
    auto conn = manager.get_connection("openai");
    EXPECT_NE(conn, nullptr);
    EXPECT_EQ(conn->status, ConnectionStatus::ACTIVE);
    EXPECT_EQ(conn->active_requests, 1);
}

TEST(MCPClientManager, ReleaseConnection) {
    MCPClientManager manager;
    MCPConfig config;
    config.provider_name = "openai";
    manager.register_provider(config);
    auto conn = manager.get_connection("openai");
    manager.release_connection(conn->id);
    EXPECT_EQ(conn->status, ConnectionStatus::IDLE);
    EXPECT_EQ(conn->active_requests, 0);
}

TEST(MCPClientManager, MultipleProviders) {
    MCPClientManager manager;
    MCPConfig openai, anthropic;
    openai.provider_name = "openai";
    anthropic.provider_name = "anthropic";
    manager.register_provider(openai);
    manager.register_provider(anthropic);
    EXPECT_EQ(manager.total_connections(), 2u);
}

TEST(MCPClientManager, UnknownProviderThrows) {
    MCPClientManager manager;
    EXPECT_THROW(manager.get_connection("unknown"), std::runtime_error);
}
