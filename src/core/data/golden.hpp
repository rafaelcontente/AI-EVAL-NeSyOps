#pragma once
#include <string>
#include <unordered_map>
#include <vector>
#include <chrono>
#include <string>
#include <unordered_map>
#include <vector>

namespace ai_eval {
namespace data {

struct GoldenEntry {
    std::string id;
    std::string domain;
    std::string question;
    std::string expected_answer;
    std::vector<std::string> context;
    std::vector<std::string> tags;
    double difficulty{0.5}; // 0.0 fácil, 1.0 difícil
};

struct DatasetStats {
    size_t total_entries{0};
    std::unordered_map<std::string, size_t> domain_counts;
    double mean_difficulty{0.0};
    std::string version;
    std::string content_hash;
};

class GoldenDataset {
  public:
    GoldenDataset() = default;

    // Carrega a partir de vetor (em produção: JSON/CSV)
    void load(const std::vector<GoldenEntry> &entries, const std::string &version);

    // Obtém entrada por ID
    const GoldenEntry *get(const std::string &id) const;

    // Filtra por domínio
    std::vector<GoldenEntry> filter_by_domain(const std::string &domain) const;

    // Filtra por dificuldade (min, max)
    std::vector<GoldenEntry> filter_by_difficulty(double min, double max) const;

    // Divide em subsets determinísticos (seeded)
    struct Split {
        std::vector<GoldenEntry> train;
        std::vector<GoldenEntry> test;
        std::vector<GoldenEntry> eval;
    };
    Split split(double train_ratio, double test_ratio, unsigned seed = 42) const;

    // Estatísticas
    DatasetStats stats() const;

    // Integridade
    std::string content_hash() const { return content_hash_; }
    std::string version() const { return version_; }

    const std::vector<GoldenEntry> &entries() const { return entries_; }

  private:
    std::vector<GoldenEntry> entries_;
    std::unordered_map<std::string, size_t> index_;
    std::string version_;
    std::string content_hash_;

    static std::string compute_hash(const std::vector<GoldenEntry> &entries);
};

} // namespace data
} // namespace ai_eval
