#include <sstream>
#include <string>
#include "report_builder.hpp"
#include <sstream>

namespace ai_eval {
namespace reporting {

std::string ReportBuilder::escape_json(const std::string &s) {
    std::string out;
    out.reserve(s.size() + 8);
    for (char c : s) {
        if (c == '"')
            out += "\\\"";
        else if (c == '\\')
            out += "\\\\";
        else if (c == '\n')
            out += "\\n";
        else if (c == '\r')
            out += "\\r";
        else if (c == '\t')
            out += "\\t";
        else
            out += c;
    }
    return out;
}

std::string ReportBuilder::escape_html(const std::string &s) {
    std::string out;
    out.reserve(s.size() + 8);
    for (char c : s) {
        if (c == '<')
            out += "&lt;";
        else if (c == '>')
            out += "&gt;";
        else if (c == '&')
            out += "&amp;";
        else if (c == '"')
            out += "&quot;";
        else
            out += c;
    }
    return out;
}

std::string ReportBuilder::build_json() const {
    std::ostringstream oss;
    oss << "{\n";
    oss << "  \"title\": \"" << escape_json(title_) << "\",\n";
    oss << "  \"author\": \"" << escape_json(author_) << "\",\n";
    oss << "  \"version\": \"" << escape_json(version_) << "\",\n";
    oss << "  \"sections\": [\n";
    for (size_t i = 0; i < sections_.size(); ++i) {
        const auto &s = sections_[i];
        oss << "    {\n";
        oss << "      \"title\": \"" << escape_json(s.title) << "\",\n";
        oss << "      \"content\": \"" << escape_json(s.content) << "\",\n";
        oss << "      \"metrics\": {";
        size_t j = 0;
        for (const auto &[k, v] : s.metrics) {
            if (j > 0)
                oss << ",";
            oss << "\n        \"" << escape_json(k) << "\": \"" << escape_json(v) << "\"";
            ++j;
        }
        if (j > 0)
            oss << "\n      ";
        oss << "}\n    }";
        if (i + 1 < sections_.size())
            oss << ",";
        oss << "\n";
    }
    oss << "  ]\n}";
    return oss.str();
}

std::string ReportBuilder::build_markdown() const {
    std::ostringstream oss;
    oss << "# " << title_ << "\n\n";
    oss << "**Author:** " << author_ << "  \n";
    oss << "**Version:** " << version_ << "\n\n";
    for (const auto &s : sections_) {
        oss << "## " << s.title << "\n\n";
        oss << s.content << "\n\n";
        if (!s.metrics.empty()) {
            oss << "| Metric | Value |\n| --- | --- |\n";
            for (const auto &[k, v] : s.metrics) {
                oss << "| " << k << " | " << v << " |\n";
            }
            oss << "\n";
        }
    }
    return oss.str();
}

std::string ReportBuilder::build_html() const {
    std::ostringstream oss;
    oss << "<!DOCTYPE html>\n<html><head><title>" << escape_html(title_)
        << "</title></head><body>\n";
    oss << "<h1>" << escape_html(title_) << "</h1>\n";
    oss << "<p><em>Author: " << escape_html(author_) << " | Version: " << escape_html(version_)
        << "</em></p>\n";
    for (const auto &s : sections_) {
        oss << "<h2>" << escape_html(s.title) << "</h2>\n";
        oss << "<p>" << escape_html(s.content) << "</p>\n";
        if (!s.metrics.empty()) {
            oss << "<table border=\"1\">\n<tr><th>Metric</th><th>Value</th></tr>\n";
            for (const auto &[k, v] : s.metrics) {
                oss << "<tr><td>" << escape_html(k) << "</td><td>" << escape_html(v)
                    << "</td></tr>\n";
            }
            oss << "</table>\n";
        }
    }
    oss << "</body></html>";
    return oss.str();
}

std::string ReportBuilder::build_text() const {
    std::ostringstream oss;
    oss << title_ << "\n" << std::string(title_.size(), '=') << "\n";
    oss << "Author: " << author_ << " | Version: " << version_ << "\n\n";
    for (const auto &s : sections_) {
        oss << s.title << "\n" << std::string(s.title.size(), '-') << "\n";
        oss << s.content << "\n\n";
        for (const auto &[k, v] : s.metrics) {
            oss << "  " << k << ": " << v << "\n";
        }
        oss << "\n";
    }
    return oss.str();
}

std::string ReportBuilder::build(Format fmt) const {
    switch (fmt) {
    case Format::JSON:
        return build_json();
    case Format::MARKDOWN:
        return build_markdown();
    case Format::HTML:
        return build_html();
    case Format::TEXT: {
        std::ostringstream oss;
        oss << title_ << "\n" << std::string(title_.size(), '=') << "\n";
        oss << "Author: " << author_ << " | Version: " << version_ << "\n\n";
        for (const auto &s : sections_) {
            oss << s.title << "\n" << std::string(s.title.size(), '-') << "\n";
            oss << s.content << "\n\n";
            for (const auto &[k, v] : s.metrics) {
                oss << "  " << k << ": " << v << "\n";
            }
            oss << "\n";
        }
        return oss.str();
    }
    }
    return "";
}

} // namespace reporting
} // namespace ai_eval
