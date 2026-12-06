#include <string>
#include "core/audit.hpp"
#include <gtest/gtest.h>

using namespace ai_eval;

TEST(AuditLog, RecordReturnsNonEmptyId) {
    AuditLog log;
    auto id = log.record("t1", "input", "output", "rules:v1");
    EXPECT_FALSE(id.empty());
    EXPECT_EQ(log.entries().size(), 1u);
}

TEST(AuditLog, IntegrityHoldsAfterRecords) {
    AuditLog log;
    log.record("t1", "in1", "out1", "r1");
    log.record("t2", "in2", "out2", "r2");
    EXPECT_TRUE(log.verify_integrity());
}

TEST(AuditLog, JsonExportValid) {
    AuditLog log;
    log.record("t1", "in", "out", "r");
    auto json = log.to_json();
    EXPECT_NE(json.find("audit_id"), std::string::npos);
    EXPECT_NE(json.find("t1"), std::string::npos);
}
