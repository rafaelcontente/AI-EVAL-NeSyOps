#include <stdexcept>
#include <string>
#include <unordered_map>
#include "http_client.hpp"
#include <curl/curl.h>
#include <sstream>
#include <stdexcept>

namespace ai_eval {
namespace mcp {

static size_t write_callback(void *contents, size_t size, size_t nmemb, void *userp) {
    size_t total_size = size * nmemb;
    std::string *str = static_cast<std::string *>(userp);
    str->append(static_cast<char *>(contents), total_size);
    return total_size;
}

HttpResponse HttpClient::post(const std::string &url, const std::string &json_body,
                              const std::unordered_map<std::string, std::string> &headers,
                              double timeout_s) {
    CURL *curl = curl_easy_init();
    if (!curl)
        throw std::runtime_error("curl_easy_init failed");

    HttpResponse resp;
    std::string response_body;

    curl_easy_setopt(curl, CURLOPT_URL, url.c_str());
    curl_easy_setopt(curl, CURLOPT_POSTFIELDS, json_body.c_str());
    curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, write_callback);
    curl_easy_setopt(curl, CURLOPT_WRITEDATA, &response_body);
    curl_easy_setopt(curl, CURLOPT_TIMEOUT, static_cast<long>(timeout_s));

    struct curl_slist *header_list = nullptr;
    for (const auto &[key, value] : headers) {
        std::string h = key + ": " + value;
        header_list = curl_slist_append(header_list, h.c_str());
    }
    curl_easy_setopt(curl, CURLOPT_HTTPHEADER, header_list);

    CURLcode res = curl_easy_perform(curl);
    if (res != CURLE_OK) {
        curl_slist_free_all(header_list);
        curl_easy_cleanup(curl);
        throw std::runtime_error(std::string("curl error: ") + curl_easy_strerror(res));
    }

    long http_code = 0;
    curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &http_code);
    resp.status_code = static_cast<int>(http_code);
    resp.body = response_body;

    curl_slist_free_all(header_list);
    curl_easy_cleanup(curl);
    return resp;
}

HttpResponse HttpClient::get(const std::string &url,
                             const std::unordered_map<std::string, std::string> &headers,
                             double timeout_s) {
    CURL *curl = curl_easy_init();
    if (!curl)
        throw std::runtime_error("curl_easy_init failed");

    HttpResponse resp;
    std::string response_body;

    curl_easy_setopt(curl, CURLOPT_URL, url.c_str());
    curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, write_callback);
    curl_easy_setopt(curl, CURLOPT_WRITEDATA, &response_body);
    curl_easy_setopt(curl, CURLOPT_TIMEOUT, static_cast<long>(timeout_s));

    struct curl_slist *header_list = nullptr;
    for (const auto &[key, value] : headers) {
        std::string h = key + ": " + value;
        header_list = curl_slist_append(header_list, h.c_str());
    }
    curl_easy_setopt(curl, CURLOPT_HTTPHEADER, header_list);

    CURLcode res = curl_easy_perform(curl);
    if (res != CURLE_OK) {
        curl_slist_free_all(header_list);
        curl_easy_cleanup(curl);
        throw std::runtime_error(std::string("curl error: ") + curl_easy_strerror(res));
    }

    long http_code = 0;
    curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &http_code);
    resp.status_code = static_cast<int>(http_code);
    resp.body = response_body;

    curl_slist_free_all(header_list);
    curl_easy_cleanup(curl);
    return resp;
}

} // namespace mcp
} // namespace ai_eval
