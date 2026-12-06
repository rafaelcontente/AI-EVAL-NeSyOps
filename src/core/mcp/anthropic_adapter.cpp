#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
#include "anthropic_adapter.hpp"
#include "http_client.hpp"
#include <sstream>

namespace ai_eval {
namespace mcp {

AnthropicAdapter::AnthropicAdapter(const ProviderConfig &config) : config_(config) {}

std::string AnthropicAdapter::build_payload(const std::vector<Message> &messages) const {
    std::ostringstream oss;
    oss << "{\"model\": \"claude-3-haiku-20240307\", \"max_tokens\": 1024, \"messages\": [";
    for (size_t i = 0; i < messages.size(); ++i) {
        if (i > 0)
            oss << ",";
        oss << "{\"role\": \"" << messages[i].role << "\", \"content\": \"" << messages[i].content
            << "\"}";
    }
    oss << "]}";
    return oss.str();
}

ProviderResponse AnthropicAdapter::complete(const std::vector<Message> &messages) {
    std::string url = config_.base_url + "/v1/messages";
    std::unordered_map<std::string, std::string> headers = {{"x-api-key", config_.api_key},
                                                            {"anthropic-version", "2023-06-01"},
                                                            {"content-type", "application/json"}};
    std::string payload = build_payload(messages);
    HttpResponse resp = HttpClient::post(url, payload, headers, config_.timeout_s);

    if (resp.status_code != 200) {
        throw std::runtime_error("Anthropic API error: " + std::to_string(resp.status_code) + " " +
                                 resp.body);
    }

    return parse_response(resp.body);
}

ProviderResponse AnthropicAdapter::parse_response(const std::string &json) const {
    ProviderResponse resp;
    resp.model = "claude-3-haiku-20240307";
    resp.latency_ms = 0.0;
    resp.input_tokens = 0;
    resp.output_tokens = 0;
    resp.cost_eur = 0.0;

    size_t pos = json.find("\"text\": \"");
    if (pos != std::string::npos) {
        pos += 8;
        size_t end = json.find("\"", pos);
        if (end != std::string::npos) {
            resp.content = json.substr(pos, end - pos);
        }
    }
    return resp;
}

} // namespace mcp
} // namespace ai_eval
