#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>
#include "openai_adapter.hpp"
#include "http_client.hpp"
#include <sstream>

namespace ai_eval {
namespace mcp {

OpenAIAdapter::OpenAIAdapter(const ProviderConfig &config) : config_(config) {}

std::string OpenAIAdapter::build_payload(const std::vector<Message> &messages) const {
    std::ostringstream oss;
    oss << "{\"model\": \"gpt-3.5-turbo\", \"messages\": [";
    for (size_t i = 0; i < messages.size(); ++i) {
        if (i > 0)
            oss << ",";
        oss << "{\"role\": \"" << messages[i].role << "\", \"content\": \"" << messages[i].content
            << "\"}";
    }
    oss << "]}";
    return oss.str();
}

ProviderResponse OpenAIAdapter::complete(const std::vector<Message> &messages) {
    std::string url = config_.base_url + "/chat/completions";
    std::unordered_map<std::string, std::string> headers = {
        {"Authorization", "Bearer " + config_.api_key}, {"Content-Type", "application/json"}};
    std::string payload = build_payload(messages);
    HttpResponse resp = HttpClient::post(url, payload, headers, config_.timeout_s);

    if (resp.status_code != 200) {
        throw std::runtime_error("OpenAI API error: " + std::to_string(resp.status_code) + " " +
                                 resp.body);
    }

    return parse_response(resp.body);
}

ProviderResponse OpenAIAdapter::parse_response(const std::string &json) const {
    // Parsing simplificado (em produção usar nlohmann/json)
    ProviderResponse resp;
    resp.model = "gpt-3.5-turbo";
    resp.latency_ms = 0.0;
    resp.input_tokens = 0;
    resp.output_tokens = 0;
    resp.cost_eur = 0.0;

    // Extrair content do JSON (simplificado)
    size_t pos = json.find("\"content\": \"");
    if (pos != std::string::npos) {
        pos += 11;
        size_t end = json.find("\"", pos);
        if (end != std::string::npos) {
            resp.content = json.substr(pos, end - pos);
        }
    }
    return resp;
}

} // namespace mcp
} // namespace ai_eval
