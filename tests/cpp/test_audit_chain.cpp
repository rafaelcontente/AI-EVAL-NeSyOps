#include "core/supervision/audit_chain.hpp"
#include <gtest/gtest.h>

using namespace ai_eval::supervision;

TEST(AuditChain, AppendCreatesEntry) {
    AuditChain chain;
    chain.append("payload1", "APPROVE");
    EXPECT_EQ(chain.size(), 1u);
    EXPECT_FALSE(chain.entries()[0].current_hash.empty());
}

TEST(AuditChain, IntegrityHolds) {
    AuditChain chain;
    chain.append("p1", "APPROVE");
    chain.append("p2", "FLAG");
    chain.append("p3", "REJECT");
    EXPECT_TRUE(chain.verify_integrity());
}

TEST(AuditChain, TamperingDetected) {
    AuditChain chain;
    chain.append("p1", "APPROVE");
    chain.append("p2", "FLAG");
    // Corrompe payload da segunda entrada
    const_cast<AuditChainEntry &>(chain.entries()[1]).payload = "TAMPERED";
    EXPECT_FALSE(chain.verify_integrity());
}

TEST(AuditChain, GenesisHasEmptyPreviousHash) {
    AuditChain chain;
    chain.append("genesis", "APPROVE");
    EXPECT_TRUE(chain.entries()[0].previous_hash.empty());
}
