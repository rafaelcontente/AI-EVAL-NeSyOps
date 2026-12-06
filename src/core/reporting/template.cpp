#include <string>
#include <unordered_map>
#include "template.hpp"
#include <sstream>

namespace ai_eval {
namespace reporting {

void TemplateEngine::set(const std::string &key, const std::string &value) {
    vars_[key] = value;
}

std::string TemplateEngine::render(const std::string &tpl) const {
    std::string result = tpl;
    for (const auto &[k, v] : vars_) {
        std::string placeholder = "{{" + k + "}}";
        size_t pos = 0;
        while ((pos = result.find(placeholder, pos)) != std::string::npos) {
            result.replace(pos, placeholder.size(), v);
            pos += v.size();
        }
    }
    return result;
}

std::string
TemplateEngine::render_with(const std::string &tpl,
                            const std::unordered_map<std::string, std::string> &ctx) const {
    std::string result = tpl;
    for (const auto &[k, v] : ctx) {
        std::string placeholder = "{{" + k + "}}";
        size_t pos = 0;
        while ((pos = result.find(placeholder, pos)) != std::string::npos) {
            result.replace(pos, placeholder.size(), v);
            pos += v.size();
        }
    }
    return result;
}

void TemplateEngine::clear() {
    vars_.clear();
}

} // namespace reporting
} // namespace ai_eval
