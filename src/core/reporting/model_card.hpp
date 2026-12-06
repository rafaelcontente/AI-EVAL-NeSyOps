#pragma once
#include <string>
#include <vector>
#include <string>
#include <vector>

namespace ai_eval {
namespace reporting {

struct ModelCardData {
    std::string model_name;
    std::string model_version;
    std::string provider;
    std::string description;
    std::string intended_use;
    std::vector<std::string> limitations;
    std::vector<std::string> ethical_considerations;
    std::vector<std::pair<std::string, std::string>> metrics;
    std::string training_data_summary;
};

class ModelCard {
  public:
    static std::string to_markdown(const ModelCardData &data);
    static std::string to_json(const ModelCardData &data);
};

} // namespace reporting
} // namespace ai_eval
