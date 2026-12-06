#pragma once
#include <string>
#include <vector>
#include <random>
#include <string>
#include <vector>

namespace ai_eval {
namespace data {

// Template para geração de test cases
struct Template {
    std::string domain;
    std::vector<std::string> question_patterns; // ex: "Quanto é {a}+{b}?"
    std::vector<std::string> context_patterns;
    double difficulty{0.5};
};

class TestCaseGenerator {
  public:
    explicit TestCaseGenerator(unsigned seed = 42);

    void add_template(const Template &t);

    // Gera N test cases determinísticos
    std::vector<std::pair<std::string, std::string>> generate(size_t count,
                                                              const std::string &domain = "") const;

    size_t template_count() const { return templates_.size(); }

  private:
    std::vector<Template> templates_;
    mutable std::mt19937 rng_;
    unsigned seed_;
};

} // namespace data
} // namespace ai_eval
