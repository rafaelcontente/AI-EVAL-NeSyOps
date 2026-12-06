#include <set>
#include <sstream>
#include <string>
#include <vector>
#include "golden.hpp"
#include <algorithm>
#include <iomanip>
#include <numeric>
#include <openssl/sha.h>
#include <random>
#include <sstream>

namespace ai_eval {
namespace data {

std::string GoldenDataset::compute_hash(const std::vector<GoldenEntry> &entries) {
    std::string payload;
    for (const auto &e : entries) {
        payload += e.id + "|" + e.question + "|" + e.expected_answer + "\n";
    }
    unsigned char hash[SHA256_DIGEST_LENGTH];
    SHA256(reinterpret_cast<const unsigned char *>(payload.data()), payload.size(), hash);
    std::ostringstream oss;
    for (int i = 0; i < SHA256_DIGEST_LENGTH; ++i)
        oss << std::hex << std::setw(2) << std::setfill('0') << static_cast<int>(hash[i]);
    return oss.str();
}

void GoldenDataset::load(const std::vector<GoldenEntry> &entries, const std::string &version) {
    entries_ = entries;
    version_ = version;
    content_hash_ = compute_hash(entries);
    index_.clear();
    for (size_t i = 0; i < entries_.size(); ++i) {
        index_[entries_[i].id] = i;
    }
}

const GoldenEntry *GoldenDataset::get(const std::string &id) const {
    auto it = index_.find(id);
    if (it == index_.end())
        return nullptr;
    return &entries_[it->second];
}

std::vector<GoldenEntry> GoldenDataset::filter_by_domain(const std::string &domain) const {
    std::vector<GoldenEntry> result;
    for (const auto &e : entries_) {
        if (e.domain == domain)
            result.push_back(e);
    }
    return result;
}

std::vector<GoldenEntry> GoldenDataset::filter_by_difficulty(double min, double max) const {
    std::vector<GoldenEntry> result;
    for (const auto &e : entries_) {
        if (e.difficulty >= min && e.difficulty <= max)
            result.push_back(e);
    }
    return result;
}

GoldenDataset::Split GoldenDataset::split(double train_ratio, double test_ratio,
                                          unsigned seed) const {
    Split s;
    // Shuffle determinístico baseado no seed
    std::vector<GoldenEntry> shuffled = entries_;
    std::mt19937 rng(seed);
    std::shuffle(shuffled.begin(), shuffled.end(), rng);

    size_t n = shuffled.size();
    size_t train_end = static_cast<size_t>(n * train_ratio);
    size_t test_end = train_end + static_cast<size_t>(n * test_ratio);

    s.train.assign(shuffled.begin(), shuffled.begin() + train_end);
    s.test.assign(shuffled.begin() + train_end, shuffled.begin() + test_end);
    s.eval.assign(shuffled.begin() + test_end, shuffled.end());
    return s;
}

DatasetStats GoldenDataset::stats() const {
    DatasetStats s;
    s.total_entries = entries_.size();
    s.version = version_;
    s.content_hash = content_hash_;
    double sum_diff = 0.0;
    for (const auto &e : entries_) {
        s.domain_counts[e.domain]++;
        sum_diff += e.difficulty;
    }
    s.mean_difficulty = entries_.empty() ? 0.0 : sum_diff / entries_.size();
    return s;
}

} // namespace data
} // namespace ai_eval
