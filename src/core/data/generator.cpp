#include <string>
#include <vector>
#include "generator.hpp"
#include <sstream>

namespace ai_eval {
namespace data {

TestCaseGenerator::TestCaseGenerator(unsigned seed) : rng_(seed), seed_(seed) {}

void TestCaseGenerator::add_template(const Template &t) {
    templates_.push_back(t);
}

std::vector<std::pair<std::string, std::string>>
TestCaseGenerator::generate(size_t count, const std::string &domain) const {
    std::vector<std::pair<std::string, std::string>> results;
    std::mt19937 local_rng(seed_);

    std::vector<const Template *> eligible;
    for (const auto &t : templates_) {
        if (domain.empty() || t.domain == domain)
            eligible.push_back(&t);
    }
    if (eligible.empty())
        return results;

    std::uniform_int_distribution<size_t> tmpl_dist(0, eligible.size() - 1);
    std::uniform_int_distribution<int> int_dist(1, 100);

    for (size_t i = 0; i < count; ++i) {
        const Template *t = eligible[tmpl_dist(local_rng)];
        if (!t->question_patterns.empty()) {
            std::string q = t->question_patterns[0];
            // Substituição simples de placeholders
            int a = int_dist(local_rng);
            int b = int_dist(local_rng);
            // Substitui {a} e {b} se existirem
            std::string qa = q;
            size_t pos;
            while ((pos = qa.find("{a}")) != std::string::npos)
                qa.replace(pos, 3, std::to_string(a));
            while ((pos = qa.find("{b}")) != std::string::npos)
                qa.replace(pos, 3, std::to_string(b));
            std::string expected = std::to_string(a + b);
            results.push_back({qa, expected});
        }
    }
    return results;
}

} // namespace data
} // namespace ai_eval
