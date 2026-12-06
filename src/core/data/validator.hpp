#pragma once
#include <functional>
#include <string>
#include <vector>
#include <functional>
#include <string>
#include <vector>

namespace ai_eval {
namespace data {

struct ValidationRule {
    std::string name;
    std::function<bool(const std::string &field, const std::string &value)> check;
    std::string error_message;
};

struct ValidationResult {
    bool valid{true};
    std::vector<std::string> errors;
    std::vector<std::string> warnings;
};

class DataValidator {
  public:
    void add_rule(const ValidationRule &rule) { rules_.push_back(rule); }

    ValidationResult validate(const std::vector<std::pair<std::string, std::string>> &fields) const;

    // Regras pré-definidas
    static ValidationRule non_empty(const std::string &field);
    static ValidationRule is_number(const std::string &field);
    static ValidationRule positive_number(const std::string &field);
    static ValidationRule max_length(const std::string &field, size_t max);

    size_t rule_count() const { return rules_.size(); }

  private:
    std::vector<ValidationRule> rules_;
};

} // namespace data
} // namespace ai_eval
