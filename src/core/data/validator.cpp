#include "validator.hpp"
#include <algorithm>
#include <string>
#include <vector>

namespace ai_eval {
namespace data {

ValidationResult
DataValidator::validate(const std::vector<std::pair<std::string, std::string>> &fields) const {
    ValidationResult r;
    for (const auto &rule : rules_) {
        for (const auto &[field, value] : fields) {
            if (field == rule.name || rule.name == "*") {
                if (!rule.check(field, value)) {
                    r.valid = false;
                    r.errors.push_back(rule.error_message + " [" + field + "=" + value + "]");
                }
            }
        }
    }
    return r;
}

ValidationRule DataValidator::non_empty(const std::string &field) {
    return {field, [](const std::string &, const std::string &v) { return !v.empty(); },
            field + " não pode estar vazio"};
}

ValidationRule DataValidator::is_number(const std::string &field) {
    return {field,
            [](const std::string &, const std::string &v) {
                if (v.empty())
                    return false;
                size_t start = (v[0] == '-' || v[0] == '+') ? 1 : 0;
                bool has_dot = false;
                for (size_t i = start; i < v.size(); ++i) {
                    if (v[i] == '.') {
                        if (has_dot)
                            return false;
                        has_dot = true;
                    } else if (!std::isdigit(static_cast<unsigned char>(v[i])))
                        return false;
                }
                return v.size() > start;
            },
            field + " deve ser um número"};
}

ValidationRule DataValidator::positive_number(const std::string &field) {
    return {field,
            [](const std::string &, const std::string &v) {
                try {
                    return std::stod(v) > 0;
                } catch (...) {
                    return false;
                }
            },
            field + " deve ser positivo"};
}

ValidationRule DataValidator::max_length(const std::string &field, size_t max) {
    return {field, [max](const std::string &, const std::string &v) { return v.size() <= max; },
            field + " excede tamanho máximo (" + std::to_string(max) + ")"};
}

} // namespace data
} // namespace ai_eval
