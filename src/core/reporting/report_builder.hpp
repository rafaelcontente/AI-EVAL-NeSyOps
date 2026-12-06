#pragma once
#include <string>
#include <unordered_map>
#include <vector>
#include <string>
#include <unordered_map>
#include <vector>

namespace ai_eval {
namespace reporting {

enum class Format { JSON, MARKDOWN, HTML, TEXT };

struct ReportSection {
    std::string title;
    std::string content;
    std::unordered_map<std::string, std::string> metrics;

    void add_metric(const std::string &key, const std::string &value) { metrics[key] = value; }
};

class ReportBuilder {
  public:
    ReportBuilder() = default;

    void set_title(const std::string &title) { title_ = title; }
    void set_author(const std::string &author) { author_ = author; }
    void set_version(const std::string &version) { version_ = version; }

    void add_section(const ReportSection &section) { sections_.push_back(section); }

    std::string build(Format fmt) const;

    std::string to_json() const { return build(Format::JSON); }
    std::string to_markdown() const { return build(Format::MARKDOWN); }
    std::string to_html() const { return build(Format::HTML); }
    std::string to_text() const { return build(Format::TEXT); }

    size_t section_count() const { return sections_.size(); }

  private:
    std::string title_;
    std::string author_;
    std::string version_;
    std::vector<ReportSection> sections_;

    std::string build_json() const;
    std::string build_markdown() const;
    std::string build_html() const;
    std::string build_text() const;

    static std::string escape_json(const std::string &s);
    static std::string escape_html(const std::string &s);
};

} // namespace reporting
} // namespace ai_eval
