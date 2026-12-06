#include <chrono>
#include <sstream>
#include <string>
#include <unordered_set>
#include <vector>
#include "lineage.hpp"
#include <ctime>
#include <iomanip>
#include <random>
#include <sstream>
#include <unordered_set>

namespace ai_eval {
namespace data {

std::string DataLineage::generate_id() {
    static std::mt19937 rng(std::random_device{}());
    std::uniform_int_distribution<uint64_t> dist;
    std::ostringstream oss;
    oss << std::hex << dist(rng) << dist(rng);
    return oss.str();
}

std::string DataLineage::now_iso() {
    auto now = std::chrono::system_clock::now();
    auto t = std::chrono::system_clock::to_time_t(now);
    std::ostringstream oss;
    oss << std::put_time(std::gmtime(&t), "%Y-%m-%dT%H:%M:%SZ");
    return oss.str();
}

std::string DataLineage::add_node(const std::string &source, const std::string &transformation,
                                  const std::string &parent_id) {
    LineageNode n;
    n.id = generate_id();
    n.source = source;
    n.transformation = transformation;
    n.timestamp = now_iso();
    n.parent_id = parent_id;
    index_[n.id] = nodes_.size();
    nodes_.push_back(std::move(n));
    return nodes_.back().id;
}

std::vector<LineageNode> DataLineage::trace(const std::string &node_id) const {
    std::vector<LineageNode> chain;
    std::string cur = node_id;
    std::unordered_set<std::string> visited;
    while (!cur.empty() && !visited.count(cur)) {
        visited.insert(cur);
        auto it = index_.find(cur);
        if (it == index_.end())
            break;
        chain.push_back(nodes_[it->second]);
        cur = nodes_[it->second].parent_id;
    }
    std::reverse(chain.begin(), chain.end());
    return chain;
}

std::string DataLineage::to_json() const {
    std::ostringstream oss;
    oss << "[\n";
    for (size_t i = 0; i < nodes_.size(); ++i) {
        const auto &n = nodes_[i];
        oss << "  {\"id\":\"" << n.id << "\",\"source\":\"" << n.source << "\",\"transform\":\""
            << n.transformation << "\",\"ts\":\"" << n.timestamp << "\",\"parent\":\""
            << n.parent_id << "\"}";
        if (i + 1 < nodes_.size())
            oss << ",";
        oss << "\n";
    }
    oss << "]";
    return oss.str();
}

} // namespace data
} // namespace ai_eval
