#include <algorithm>
#include <string>
#include <vector>
#include "rules.hpp"
#include <algorithm>

namespace ai_eval {
namespace symbolic {

bool RuleEngine::eval_condition(const FactStore &store, const Condition &c) {
    auto it = store.find(c.key);
    switch (c.op) {
    case Op::EXISTS:
        return it != store.end();
    case Op::NOT_EXISTS:
        return it == store.end();
    case Op::EQ:
        return it != store.end() && !c.values.empty() && it->second == c.values[0];
    case Op::NE:
        return it != store.end() && (c.values.empty() || it->second != c.values[0]);
    case Op::IN:
        return it != store.end() &&
               std::find(c.values.begin(), c.values.end(), it->second) != c.values.end();
    case Op::NOT_IN:
        return it == store.end() ||
               std::find(c.values.begin(), c.values.end(), it->second) == c.values.end();
    }
    return false;
}

std::vector<Violation> RuleEngine::check(const FactStore &store) const {
    std::vector<Violation> violations;
    for (const auto &r : rules_) {
        bool all_true = true;
        for (const auto &c : r.conditions) {
            if (!eval_condition(store, c)) {
                all_true = false;
                break;
            }
        }
        if (!all_true)
            continue; // regra não aplicável

        // Condições verdadeiras → conclusão obrigatória
        auto it = store.find(r.conclusion_key);
        bool satisfied = (it != store.end() && it->second == r.conclusion_value);
        if (!satisfied) {
            std::string expl = "Regra '" + r.description + "' disparada: " + r.conclusion_key +
                               " deveria ser '" + r.conclusion_value + "' mas é '" +
                               (it == store.end() ? "(ausente)" : it->second) + "'";
            violations.push_back({r.id, "conclusão não satisfeita", r.severity, expl});
        }
    }
    return violations;
}

} // namespace symbolic
} // namespace ai_eval
