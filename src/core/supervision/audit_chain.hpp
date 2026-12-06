#pragma once
#include <chrono>
#include <string>
#include <vector>
#include <chrono>
#include <string>
#include <vector>

namespace ai_eval {
namespace supervision {

struct AuditChainEntry {
    std::string entry_id;
    std::string previous_hash; // hash da entrada anterior (genesis = "")
    std::string current_hash;  // SHA-256(previous_hash + payload)
    std::string payload;       // JSON ou descrição da decisão
    std::string decision;      // APPROVE/FLAG/REJECT/ESCALATE
    std::chrono::system_clock::time_point timestamp;
};

class AuditChain {
  public:
    AuditChain() = default;

    // Adiciona entrada (hash encadeado)
    std::string append(const std::string &payload, const std::string &decision);

    // Verifica integridade da cadeia inteira
    bool verify_integrity() const;

    // Retorna todas as entradas
    const std::vector<AuditChainEntry> &entries() const { return entries_; }

    // Exporta para JSON
    std::string to_json() const;

    size_t size() const { return entries_.size(); }

  private:
    std::vector<AuditChainEntry> entries_;

    static std::string sha256(const std::string &data);
    static std::string generate_id();
};

} // namespace supervision
} // namespace ai_eval
