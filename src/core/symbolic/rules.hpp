#pragma once
#include <string>
#include <unordered_map>
#include <vector>
#include <string>
#include <unordered_map>
#include <vector>

namespace ai_eval {
namespace symbolic {

// Facto: par chave-valor (extraído da resposta/contexto)
struct Fact {
    std::string key;
    std::string value;
};
using FactStore = std::unordered_map<std::string, std::string>;

enum class Op { EQ, NE, IN, NOT_IN, EXISTS, NOT_EXISTS };

// Literal: condição sobre um facto
struct Condition {
    std::string key;
    Op op{Op::EQ};
    std::vector<std::string> values;
};

enum class Severity { HARD, SOFT }; // HARD = bloqueia, SOFT = avisa

// Regra: se todas as condições verdadeiras, a conclusão DEVE estar no store
struct Rule {
    std::string id;
    std::vector<Condition> conditions;
    std::string conclusion_key;
    std::string conclusion_value;
    Severity severity{Severity::HARD};
    std::string description;
};

struct Violation {
    std::string rule_id;
    std::string message;
    Severity severity;
    std::string explanation; // explicabilidade simbólica
};

class RuleEngine {
  public:
    void add_rule(const Rule &rule) { rules_.push_back(rule); }

    size_t rule_count() const { return rules_.size(); }

    // Avalia uma condição contra o store
    static bool eval_condition(const FactStore &store, const Condition &c);

    // Verifica todas as regras; devolve violações
    std::vector<Violation> check(const FactStore &store) const;

  private:
    std::vector<Rule> rules_;
};

} // namespace symbolic
} // namespace ai_eval
