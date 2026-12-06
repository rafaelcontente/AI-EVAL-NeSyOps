#include "core/data/golden.hpp"
#include <gtest/gtest.h>
#include <vector>

using namespace ai_eval::data;

static std::vector<GoldenEntry> make_entries() {
    return {
        {"g1", "math", "2+2?", "4", {}, {"easy"}, 0.2},
        {"g2", "math", "3*5?", "15", {}, {"medium"}, 0.5},
        {"g3", "geo", "capital PT?", "lisboa", {"portugal"}, {"easy"}, 0.1},
        {"g4", "geo", "capital ES?", "madrid", {"espanha"}, {"medium"}, 0.4},
        {"g5", "hist", "ano descoberta?", "1498", {}, {"hard"}, 0.9},
    };
}

TEST(GoldenDataset, LoadAndStats) {
    GoldenDataset ds;
    ds.load(make_entries(), "v1.0");
    auto s = ds.stats();
    EXPECT_EQ(s.total_entries, 5u);
    EXPECT_EQ(s.version, "v1.0");
    EXPECT_EQ(s.domain_counts["math"], 2u);
    EXPECT_EQ(s.domain_counts["geo"], 2u);
}

TEST(GoldenDataset, GetById) {
    GoldenDataset ds;
    ds.load(make_entries(), "v1.0");
    auto *e = ds.get("g3");
    ASSERT_NE(e, nullptr);
    EXPECT_EQ(e->expected_answer, "lisboa");
    EXPECT_EQ(ds.get("unknown"), nullptr);
}

TEST(GoldenDataset, FilterByDomain) {
    GoldenDataset ds;
    ds.load(make_entries(), "v1.0");
    auto math = ds.filter_by_domain("math");
    EXPECT_EQ(math.size(), 2u);
    auto empty = ds.filter_by_domain("xxx");
    EXPECT_TRUE(empty.empty());
}

TEST(GoldenDataset, FilterByDifficulty) {
    GoldenDataset ds;
    ds.load(make_entries(), "v1.0");
    auto hard = ds.filter_by_difficulty(0.8, 1.0);
    EXPECT_EQ(hard.size(), 1u);
    EXPECT_EQ(hard[0].id, "g5");
}

TEST(GoldenDataset, SplitDeterministic) {
    GoldenDataset ds;
    ds.load(make_entries(), "v1.0");
    auto a = ds.split(0.6, 0.2, 42);
    auto b = ds.split(0.6, 0.2, 42);
    EXPECT_EQ(a.train.size(), b.train.size());
    EXPECT_EQ(a.test.size(), b.test.size());
    EXPECT_EQ(a.eval.size(), b.eval.size());
}

TEST(GoldenDataset, ContentHashStable) {
    GoldenDataset ds;
    ds.load(make_entries(), "v1.0");
    auto h1 = ds.content_hash();
    ds.load(make_entries(), "v1.0");
    auto h2 = ds.content_hash();
    EXPECT_EQ(h1, h2);
    EXPECT_FALSE(h1.empty());
}
