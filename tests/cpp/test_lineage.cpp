#include "core/data/lineage.hpp"
#include <gtest/gtest.h>

using namespace ai_eval::data;

TEST(Lineage, AddNodeAndTrace) {
    DataLineage lin;
    auto root = lin.add_node("file:golden.json", "load", "");
    auto child = lin.add_node("api:filter", "filter:domain=math", root);
    EXPECT_EQ(lin.size(), 2u);
    auto chain = lin.trace(child);
    EXPECT_EQ(chain.size(), 2u);
    EXPECT_EQ(chain[0].id, root);
    EXPECT_EQ(chain[1].id, child);
}

TEST(Lineage, TraceRootOnly) {
    DataLineage lin;
    auto root = lin.add_node("file:x.json", "load", "");
    auto chain = lin.trace(root);
    EXPECT_EQ(chain.size(), 1u);
}

TEST(Lineage, TraceUnknownReturnsEmpty) {
    DataLineage lin;
    auto chain = lin.trace("unknown");
    EXPECT_TRUE(chain.empty());
}

TEST(Lineage, MultiLevelChain) {
    DataLineage lin;
    auto a = lin.add_node("src", "load", "");
    auto b = lin.add_node("a", "transform1", a);
    auto c = lin.add_node("b", "transform2", b);
    auto chain = lin.trace(c);
    EXPECT_EQ(chain.size(), 3u);
    EXPECT_EQ(chain[0].id, a);
    EXPECT_EQ(chain[1].id, b);
    EXPECT_EQ(chain[2].id, c);
}
