#pragma once
#include <string>
#include <unordered_map>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace ai_eval {
namespace symbolic {

// Ontologia minimalista: classes com hierarquia + propriedades com dominio/rango
class Ontology {
  public:
    void add_class(const std::string &cls, const std::string &parent = "");
    void add_property(const std::string &prop, const std::string &domain, const std::string &range);

    bool has_class(const std::string &cls) const;
    bool is_subclass_of(const std::string &cls, const std::string &ancestor) const;
    bool has_property(const std::string &prop) const;

    // Valida tripla (sujeito é da classe, objeto é da classe)
    bool validate_triple(const std::string &subject_class, const std::string &property,
                         const std::string &object_class) const;

    std::string last_error() const { return last_error_; }

  private:
    std::unordered_map<std::string, std::string> parents_; // cls -> parent
    struct PropDef {
        std::string domain;
        std::string range;
    };
    std::unordered_map<std::string, PropDef> properties_;
    mutable std::string last_error_;
};

} // namespace symbolic
} // namespace ai_eval
