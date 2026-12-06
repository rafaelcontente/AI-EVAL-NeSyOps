#include "ontology.hpp"
#include <string>
#include <unordered_set>

namespace ai_eval {
namespace symbolic {

void Ontology::add_class(const std::string &cls, const std::string &parent) {
    parents_[cls] = parent;
}

void Ontology::add_property(const std::string &prop, const std::string &domain,
                            const std::string &range) {
    properties_[prop] = PropDef{domain, range};
}

bool Ontology::has_class(const std::string &cls) const {
    return parents_.count(cls) > 0;
}

bool Ontology::is_subclass_of(const std::string &cls, const std::string &ancestor) const {
    if (!has_class(cls) || !has_class(ancestor))
        return false;
    std::string cur = cls;
    std::unordered_set<std::string> visited;
    while (!cur.empty() && !visited.count(cur)) {
        if (cur == ancestor)
            return true;
        visited.insert(cur);
        cur = parents_.at(cur);
    }
    return false;
}

bool Ontology::has_property(const std::string &prop) const {
    return properties_.count(prop) > 0;
}

bool Ontology::validate_triple(const std::string &subject_class, const std::string &property,
                               const std::string &object_class) const {
    last_error_.clear();
    if (!has_property(property)) {
        last_error_ = "propriedade desconhecida: " + property;
        return false;
    }
    const auto &def = properties_.at(property);
    if (!is_subclass_of(subject_class, def.domain)) {
        last_error_ = "sujeito '" + subject_class + "' não pertence ao domínio '" + def.domain +
                      "' da propriedade '" + property + "'";
        return false;
    }
    if (!is_subclass_of(object_class, def.range)) {
        last_error_ = "objeto '" + object_class + "' não pertence ao rango '" + def.range +
                      "' da propriedade '" + property + "'";
        return false;
    }
    return true;
}

} // namespace symbolic
} // namespace ai_eval
