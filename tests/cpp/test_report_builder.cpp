#include "core/reporting/report_builder.hpp"
#include <gtest/gtest.h>
#include <string>

using namespace ai_eval::reporting;

TEST(ReportBuilder, JsonOutput) {
    ReportBuilder rb;
    rb.set_title("Test Report");
    rb.set_author("Rafael");
    rb.set_version("1.0");
    ReportSection s;
    s.title = "Metrics";
    s.content = "All good";
    s.metrics["accuracy"] = "0.95";
    rb.add_section(s);
    auto json = rb.to_json();
    EXPECT_NE(json.find("Test Report"), std::string::npos);
    EXPECT_NE(json.find("accuracy"), std::string::npos);
    EXPECT_NE(json.find("0.95"), std::string::npos);
}

TEST(ReportBuilder, MarkdownOutput) {
    ReportBuilder rb;
    rb.set_title("MD Report");
    rb.set_author("Rafael");
    rb.set_version("1.0");
    ReportSection s;
    s.title = "Section 1";
    s.content = "Content here";
    rb.add_section(s);
    auto md = rb.to_markdown();
    EXPECT_NE(md.find("# MD Report"), std::string::npos);
    EXPECT_NE(md.find("## Section 1"), std::string::npos);
}

TEST(ReportBuilder, HtmlOutput) {
    ReportBuilder rb;
    rb.set_title("HTML Report");
    rb.set_author("Rafael");
    rb.set_version("1.0");
    ReportSection s;
    s.title = "Sec";
    s.content = "<script>alert('xss')</script>";
    rb.add_section(s);
    auto html = rb.to_html();
    EXPECT_NE(html.find("<h1>HTML Report</h1>"), std::string::npos);
    // XSS deve estar escaped
    EXPECT_EQ(html.find("<script>"), std::string::npos);
    EXPECT_NE(html.find("&lt;script&gt;"), std::string::npos);
}

TEST(ReportBuilder, MultipleSections) {
    ReportBuilder rb;
    rb.set_title("Multi");
    rb.set_author("R");
    rb.set_version("1.0");
    for (int i = 0; i < 3; ++i) {
        ReportSection s;
        s.title = "Section " + std::to_string(i);
        s.content = "Content " + std::to_string(i);
        rb.add_section(s);
    }
    EXPECT_EQ(rb.section_count(), 3u);
}
