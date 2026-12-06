#include <string>
#include "core/reporting/audit_exporter.hpp"
#include <gtest/gtest.h>

using namespace ai_eval::reporting;
using namespace ai_eval::supervision;

TEST(AuditExporter, ExportChainJson) {
    AuditChain chain;
    chain.append("p1", "APPROVE");
    chain.append("p2", "FLAG");
    auto exp = AuditExporter::export_chain(chain, "json");
    EXPECT_EQ(exp.format, "json");
    EXPECT_EQ(exp.entry_count, 2u);
    EXPECT_NE(exp.content.find("p1"), std::string::npos);
    EXPECT_FALSE(exp.integrity_hash.empty());
}

TEST(AuditExporter, ExportChainCsv) {
    AuditChain chain;
    chain.append("p1", "APPROVE");
    auto exp = AuditExporter::export_chain(chain, "csv");
    EXPECT_EQ(exp.format, "csv");
    EXPECT_NE(exp.content.find("id,prev_hash"), std::string::npos);
    EXPECT_NE(exp.content.find("p1"), std::string::npos);
}

TEST(AuditExporter, IntegrityHashDeterministic) {
    AuditChain chain;
    chain.append("p1", "APPROVE");
    auto a = AuditExporter::export_chain(chain, "json");
    auto b = AuditExporter::export_chain(chain, "json");
    EXPECT_EQ(a.integrity_hash, b.integrity_hash);
}
