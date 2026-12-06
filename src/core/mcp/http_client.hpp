#pragma once
#include <string>
#include <unordered_map>
#include <string>
#include <unordered_map>

namespace ai_eval {
namespace mcp {

struct HttpResponse {
    int status_code{0};
    std::string body;
    std::unordered_map<std::string, std::string> headers;
};

class HttpClient {
  public:
    static HttpResponse post(const std::string &url, const std::string &json_body,
                             const std::unordered_map<std::string, std::string> &headers,
                             double timeout_s);

    static HttpResponse get(const std::string &url,
                            const std::unordered_map<std::string, std::string> &headers,
                            double timeout_s);
};

} // namespace mcp
} // namespace ai_eval
