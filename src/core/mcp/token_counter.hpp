#pragma once
#include <string>
#include <string>
#include <unordered_map>

namespace ai_eval {
namespace mcp {

class TokenCounter {
  public:
    // Estimativa simples: ~4 caracteres por token (OpenAI)
    static size_t estimate_tokens(const std::string &text);

    // Contagem por provider (OpenAI usa tiktoken, outros estimam)
    static size_t count_tokens(const std::string &text, const std::string &provider);

    // Custo total
    static double compute_cost(size_t input_tokens, size_t output_tokens, double input_price_per_1k,
                               double output_price_per_1k);
};

} // namespace mcp
} // namespace ai_eval
