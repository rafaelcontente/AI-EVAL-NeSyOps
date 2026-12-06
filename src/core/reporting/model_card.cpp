#include <sstream>
#include <string>
#include "model_card.hpp"
#include <sstream>

namespace ai_eval {
namespace reporting {

std::string ModelCard::to_markdown(const ModelCardData &d) {
    std::ostringstream oss;
    oss << "# Model Card: " << d.model_name << "\n\n";
    oss << "**Version:** " << d.model_version << "  \n";
    oss << "**Provider:** " << d.provider << "\n\n";
    oss << "## Description\n\n" << d.description << "\n\n";
    oss << "## Intended Use\n\n" << d.intended_use << "\n\n";
    if (!d.limitations.empty()) {
        oss << "## Limitations\n\n";
        for (const auto &l : d.limitations)
            oss << "- " << l << "\n";
        oss << "\n";
    }
    if (!d.ethical_considerations.empty()) {
        oss << "## Ethical Considerations\n\n";
        for (const auto &e : d.ethical_considerations)
            oss << "- " << e << "\n";
        oss << "\n";
    }
    if (!d.metrics.empty()) {
        oss << "## Performance Metrics\n\n";
        oss << "| Metric | Value |\n| --- | --- |\n";
        for (const auto &[k, v] : d.metrics) {
            oss << "| " << k << " | " << v << " |\n";
        }
        oss << "\n";
    }
    if (!d.training_data_summary.empty()) {
        oss << "## Training Data\n\n" << d.training_data_summary << "\n";
    }
    return oss.str();
}

std::string ModelCard::to_json(const ModelCardData &d) {
    std::ostringstream oss;
    oss << "{\n";
    oss << "  \"model_name\": \"" << d.model_name << "\",\n";
    oss << "  \"model_version\": \"" << d.model_version << "\",\n";
    oss << "  \"provider\": \"" << d.provider << "\",\n";
    oss << "  \"description\": \"" << d.description << "\",\n";
    oss << "  \"intended_use\": \"" << d.intended_use << "\",\n";
    oss << "  \"limitations\": [";
    for (size_t i = 0; i < d.limitations.size(); ++i) {
        if (i > 0)
            oss << ", ";
        oss << "\"" << d.limitations[i] << "\"";
    }
    oss << "],\n";
    oss << "  \"ethical_considerations\": [";
    for (size_t i = 0; i < d.ethical_considerations.size(); ++i) {
        if (i > 0)
            oss << ", ";
        oss << "\"" << d.ethical_considerations[i] << "\"";
    }
    oss << "],\n";
    oss << "  \"metrics\": {";
    for (size_t i = 0; i < d.metrics.size(); ++i) {
        if (i > 0)
            oss << ", ";
        oss << "\"" << d.metrics[i].first << "\": \"" << d.metrics[i].second << "\"";
    }
    oss << "}\n}";
    return oss.str();
}

} // namespace reporting
} // namespace ai_eval
