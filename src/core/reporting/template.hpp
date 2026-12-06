#pragma once
#include <string>
#include <unordered_map>
#include <string>
#include <unordered_map>
#include <vector>

namespace ai_eval {
namespace reporting {

class TemplateEngine {
  public:
    // Regista um placeholder {{key}} -> value
    void set(const std::string &key, const std::string &value);

    // Renderiza um template substituindo {{key}} pelos valores
    std::string render(const std::string &tpl) const;

    // Renderiza com contexto local (não persiste)
    std::string render_with(const std::string &tpl,
                            const std::unordered_map<std::string, std::string> &ctx) const;

    // Limpa todas as variáveis
    void clear();

    size_t variable_count() const { return vars_.size(); }

  private:
    std::unordered_map<std::string, std::string> vars_;
};

} // namespace reporting
} // namespace ai_eval
