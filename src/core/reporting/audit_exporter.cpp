#include <set>
#include <sstream>
#include <string>
#include "audit_exporter.hpp"
#include <iomanip>
#include <openssl/sha.h>
#include <sstream>

namespace ai_eval {
namespace reporting {

std::string AuditExporter::compute_integrity_hash(const std::string &content) {
    unsigned char hash[SHA256_DIGEST_LENGTH];
    SHA256(reinterpret_cast<const unsigned char *>(content.data()), content.size(), hash);
    std::ostringstream oss;
    for (int i = 0; i < SHA256_DIGEST_LENGTH; ++i)
        oss << std::hex << std::setw(2) << std::setfill('0') << static_cast<int>(hash[i]);
    return oss.str();
}

AuditExport AuditExporter::export_chain(const supervision::AuditChain &chain,
                                        const std::string &format) {
    AuditExport e;
    e.format = format;
    e.entry_count = chain.size();

    if (format == "json") {
        e.content = chain.to_json();
    } else if (format == "csv") {
        std::ostringstream oss;
        oss << "id,prev_hash,hash,decision,payload\n";
        for (const auto &entry : chain.entries()) {
            oss << entry.entry_id << "," << entry.previous_hash << "," << entry.current_hash << ","
                << entry.decision << "," << entry.payload << "\n";
        }
        e.content = oss.str();
    } else {
        e.content = chain.to_json();
    }
    e.integrity_hash = compute_integrity_hash(e.content);
    return e;
}

AuditExport AuditExporter::export_log(const AuditLog &log, const std::string &format) {
    AuditExport e;
    e.format = format;
    e.entry_count = log.entries().size();
    e.content = log.to_json();
    e.integrity_hash = compute_integrity_hash(e.content);
    return e;
}

} // namespace reporting
} // namespace ai_eval
