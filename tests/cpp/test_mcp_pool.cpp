#include <chrono>
#include <thread>
#include "core/mcp/pool.hpp"
#include <gtest/gtest.h>
#include <thread>

using namespace ai_eval::mcp;

TEST(ConnectionPool, Initialize) {
    ConnectionPool pool(3);
    MCPConfig config;
    config.provider_name = "openai";
    pool.initialize(config);
    EXPECT_EQ(pool.size(), 3u);
    EXPECT_EQ(pool.available(), 3u);
    EXPECT_EQ(pool.in_use(), 0u);
}

TEST(ConnectionPool, AcquireAndRelease) {
    ConnectionPool pool(2);
    MCPConfig config;
    config.provider_name = "openai";
    pool.initialize(config);
    auto conn = pool.acquire();
    EXPECT_EQ(pool.available(), 1u);
    EXPECT_EQ(pool.in_use(), 1u);
    pool.release(conn);
    EXPECT_EQ(pool.available(), 2u);
    EXPECT_EQ(pool.in_use(), 0u);
}

TEST(ConnectionPool, AcquireAllBlocks) {
    ConnectionPool pool(1);
    MCPConfig config;
    config.provider_name = "openai";
    pool.initialize(config);
    auto conn = pool.acquire();
    std::thread t([&pool]() {
        auto conn2 = pool.acquire(); // deve bloquear
        pool.release(conn2);
    });
    std::this_thread::sleep_for(std::chrono::milliseconds(50));
    pool.release(conn);
    t.join();
    EXPECT_EQ(pool.available(), 1u);
}
