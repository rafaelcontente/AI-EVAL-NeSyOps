#pragma once
#include <chrono>
#include <string>
#include <vector>
#include <chrono>
#include <string>
#include <vector>

namespace ai_eval {

struct AuditEntry {
    std::string audit_id;
    std::string test_id;
    std::string input_hash;  // SHA-256 do input
    std::string output_hash; // SHA-256 da resposta
    std::string rules_applied;
    std::chrono::system_clock::time_point timestamp;
};

class AuditLog {
  public:
    AuditLog() = default;

    // Regista entrada, devolve audit_id
    std::string record(const std::string &test_id, const std::string &input,
                       const std::string &output, const std::string &rules_applied);

    // Retorna todas as entradas (para inspeção)
    const std::vector<AuditEntry> &entries() const { return entries_; }

    // Verifica integridade: recalcula hashes e compara
    bool verify_integrity() const;

    // Exporta para JSON simples
    std::string to_json() const;

  private:
    std::vector<AuditEntry> entries_;

    static std::string sha256(const std::string &data);
    static std::string generate_id();
};

} // namespace ai_eval
