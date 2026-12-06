#pragma once
#include <string>
#include "../audit.hpp"
#include "../supervision/audit_chain.hpp"
#include <string>

namespace ai_eval {
namespace reporting {

struct AuditExport {
    std::string format; // "json", "csv"
    std::string content;
    size_t entry_count{0};
    std::string integrity_hash; // SHA-256 do conteúdo exportado
};

class AuditExporter {
  public:
    // Exporta AuditChain para JSON/CSV
    static AuditExport export_chain(const supervision::AuditChain &chain,
                                    const std::string &format);

    // Exporta AuditLog (M1) para JSON
    static AuditExport export_log(const AuditLog &log, const std::string &format);

    // Gera hash de integridade do export (prova de não-tampering)
    static std::string compute_integrity_hash(const std::string &content);
};

} // namespace reporting
} // namespace ai_eval
