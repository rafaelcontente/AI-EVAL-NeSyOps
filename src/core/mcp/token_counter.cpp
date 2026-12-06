#include <string>
#include "token_counter.hpp"

namespace ai_eval {
namespace mcp {

size_t TokenCounter::estimate_tokens(const std::string &text) {
    // Aproximação: 1 token ≈ 4 caracteres em inglês
    return text.size() / 4 + (text.size() % 4 > 0 ? 1 : 0);
}

size_t TokenCounter::count_tokens(const std::string &text, const std::string &provider) {
    if (provider == "openai") {
        return estimate_tokens(text); // Em produção: tiktoken
    } else if (provider == "anthropic") {
        return estimate_tokens(text); // Em produção: tokenizer oficial
    } else if (provider == "google") {
        return estimate_tokens(text); // Em produção: SentencePiece
    }
    return estimate_tokens(text);
}

double TokenCounter::compute_cost(size_t input_tokens, size_t output_tokens,
                                  double input_price_per_1k, double output_price_per_1k) {
    return (input_tokens * input_price_per_1k + output_tokens * output_price_per_1k) / 1000.0;
}

} // namespace mcp
} // namespace ai_eval
