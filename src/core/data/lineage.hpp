#pragma once
#include <string>
#include <unordered_map>
#include <vector>
#include <chrono>
#include <unordered_map>
#include <string>
#include <vector>

namespace ai_eval {
namespace data {

struct LineageNode {
    std::string id;
    std::string source;         // origem (ex: "api:openai", "file:golden.json")
    std::string transformation; // ex: "filter:domain=math", "split:test"
    std::string timestamp;
    std::string parent_id;
};

class DataLineage {
  public:
    DataLineage() = default;

    // Regista um novo nó
    std::string add_node(const std::string &source, const std::string &transformation,
                         const std::string &parent_id = "");

    // Retorna cadeia completa de proveniência
    std::vector<LineageNode> trace(const std::string &node_id) const;

    // Exporta para JSON simples
    std::string to_json() const;

    const std::vector<LineageNode> &nodes() const { return nodes_; }
    size_t size() const { return nodes_.size(); }

  private:
    std::vector<LineageNode> nodes_;
    std::unordered_map<std::string, size_t> index_;

    static std::string now_iso();
    static std::string generate_id();
};

} // namespace data
} // namespace ai_eval
