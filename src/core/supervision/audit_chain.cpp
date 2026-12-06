#include <chrono>
#include <set>
#include <sstream>
#include <string>
#include "audit_chain.hpp"
#include <iomanip>
#include <openssl/sha.h>
#include <random>
#include <sstream>

namespace ai_eval {
namespace supervision {

std::string AuditChain::sha256(const std::string &data) {
    unsigned char hash[SHA256_DIGEST_LENGTH];
    SHA256(reinterpret_cast<const unsigned char *>(data.data()), data.size(), hash);
    std::ostringstream oss;
    for (int i = 0; i < SHA256_DIGEST_LENGTH; ++i)
        oss << std::hex << std::setw(2) << std::setfill('0') << static_cast<int>(hash[i]);
    return oss.str();
}

std::string AuditChain::generate_id() {
    static std::mt19937 rng(std::random_device{}());
    std::uniform_int_distribution<uint64_t> dist;
    std::ostringstream oss;
    oss << std::hex << dist(rng) << dist(rng);
    return oss.str();
}

std::string AuditChain::append(const std::string &payload, const std::string &decision) {
    AuditChainEntry e;
    e.entry_id = generate_id();
    e.previous_hash = entries_.empty() ? "" : entries_.back().current_hash;
    e.payload = payload;
    e.decision = decision;
    e.timestamp = std::chrono::system_clock::now();
    // Hash encadeado: SHA-256(previous_hash + payload + decision + entry_id)
    std::string to_hash = e.previous_hash + payload + decision + e.entry_id;
    e.current_hash = sha256(to_hash);
    entries_.push_back(std::move(e));
    return entries_.back().entry_id;
}

bool AuditChain::verify_integrity() const {
    for (size_t i = 0; i < entries_.size(); ++i) {
        const auto &e = entries_[i];
        // Verifica previous_hash
        if (i == 0) {
            if (!e.previous_hash.empty())
                return false;
        } else {
            if (e.previous_hash != entries_[i - 1].current_hash)
                return false;
        }
        // Verifica current_hash
        std::string to_hash = e.previous_hash + e.payload + e.decision + e.entry_id;
        if (sha256(to_hash) != e.current_hash)
            return false;
    }
    return true;
}

std::string AuditChain::to_json() const {
    std::ostringstream oss;
    oss << "[\n";
    for (size_t i = 0; i < entries_.size(); ++i) {
        const auto &e = entries_[i];
        oss << "  {\"id\":\"" << e.entry_id << "\",\"prev\":\"" << e.previous_hash
            << "\",\"hash\":\"" << e.current_hash << "\",\"decision\":\"" << e.decision
            << "\",\"payload\":\"" << e.payload << "\"}";
        if (i + 1 < entries_.size())
            oss << ",";
        oss << "\n";
    }
    oss << "]";
    return oss.str();
}

} // namespace supervision
} // namespace ai_eval
