#include <stdexcept>
#include "core/mcp/config.hpp"
#include <gtest/gtest.h>

using namespace ai_eval::mcp;

TEST(MCPConfig, LoadFromEnv) {
    ConfigManager &mgr = ConfigManager::instance();
    mgr.load_from_env();
    // Sem variáveis de ambiente, não deve ter providers
    EXPECT_FALSE(mgr.has_provider("openai"));
}

TEST(MCPConfig, GetProviderThrows) {
    ConfigManager &mgr = ConfigManager::instance();
    EXPECT_THROW(mgr.get_provider("nonexistent"), std::runtime_error);
}

TEST(MCPConfig, SingletonInstance) {
    ConfigManager &a = ConfigManager::instance();
    ConfigManager &b = ConfigManager::instance();
    EXPECT_EQ(&a, &b);
}
