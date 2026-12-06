#include <chrono>
#include <set>
#include <sstream>
#include <string>
#include "audit.hpp"
#include <iomanip>
#include <openssl/sha.h>
#include <random>
#include <sstream>
#include <stdexcept>

namespace ai_eval {

std::string AuditLog::sha256(const std::string &data) {
    unsigned char hash[SHA256_DIGEST_LENGTH];
    SHA256(reinterpret_cast<const unsigned char *>(data.data()), data.size(), hash);
    std::ostringstream oss;
    for (int i = 0; i < SHA256_DIGEST_LENGTH; ++i)
        oss << std::hex << std::setw(2) << std::setfill('0') << static_cast<int>(hash[i]);
    return oss.str();
}

std::string AuditLog::generate_id() {
    static std::mt19937 rng(std::random_device{}());
    std::uniform_int_distribution<uint64_t> dist;
    std::ostringstream oss;
    oss << std::hex << dist(rng) << dist(rng);
    return oss.str();
}

std::string AuditLog::record(const std::string &test_id, const std::string &input,
                             const std::string &output, const std::string &rules_applied) {
    AuditEntry e;
    e.audit_id = generate_id();
    e.test_id = test_id;
    e.input_hash = sha256(input);
    e.output_hash = sha256(output);
    e.rules_applied = rules_applied;
    e.timestamp = std::chrono::system_clock::now();

    // GUARDAR o ID ANTES do move, senão e.audit_id fica indeterminado
    std::string id = e.audit_id;
    entries_.push_back(std::move(e));
    return id;
}

bool AuditLog::verify_integrity() const {
    for (const auto &e : entries_) {
        if (e.input_hash.empty() || e.output_hash.empty() || e.audit_id.empty())
            return false;
        if (e.input_hash.size() != 64 || e.output_hash.size() != 64)
            return false;
    }
    return true;
}

std::string AuditLog::to_json() const {
    std::ostringstream oss;
    oss << "[\n";
    for (size_t i = 0; i < entries_.size(); ++i) {
        const auto &e = entries_[i];
        oss << "  {\"audit_id\":\"" << e.audit_id << "\",\"test_id\":\"" << e.test_id
            << "\",\"input_hash\":\"" << e.input_hash << "\",\"output_hash\":\"" << e.output_hash
            << "\",\"rules\":\"" << e.rules_applied << "\"}";
        if (i + 1 < entries_.size())
            oss << ",";
        oss << "\n";
    }
    oss << "]";
    return oss.str();
}

} // namespace ai_eval
