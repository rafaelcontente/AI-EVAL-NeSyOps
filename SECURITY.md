# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 0.8.x   | :white_check_mark: |
| < 0.8   | :x:                |

## Reporting a Vulnerability

We take security seriously. If you discover a security vulnerability, please follow these steps:

### Do NOT
- Open a public GitHub issue
- Discuss the vulnerability in public forums
- Share the vulnerability details on social media

### DO
1. **Email us directly** at security@nesyops.ai (or create a private advisory via GitHub Security tab)
2. Include detailed information:
   - Type of vulnerability (e.g., hardcoded secret, injection, auth bypass)
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)
3. Allow us **72 hours** to acknowledge receipt
4. Allow us **30 days** to investigate and patch before public disclosure

## Security Best Practices

### Secrets Management
- **NEVER** commit `.env` files with real credentials
- Use `.env.example` as a template with placeholder values
- Rotate API keys immediately if accidentally committed
- Use environment variables or secret managers in production

### API Keys
The following environment variables contain sensitive credentials:
- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY`
- `GOOGLE_API_KEY`
- `MISTRAL_API_KEY`
- `GROQ_API_KEY`
- `MCP_TEST_API_KEY`

### Network Security
- The API server binds to `0.0.0.0` by default — restrict in production
- Use reverse proxy (nginx, traefik) with TLS in production
- Enable `EU_AI_ACT_ENABLED` and `GDPR_PII_DETECTION` for compliance

### Dependency Security
- Run `pip-audit` or `safety check` regularly
- Review `requirements.txt` before upgrading
- Pin dependencies in production

## Security Features

- [x] Immutable audit chain for all evaluations
- [x] GDPR compliance checking
- [x] EU AI Act risk classification
- [x] Kill switch for latency/error rate anomalies
- [x] Model drift detection
- [ ] Secret scanning in CI (planned)
- [ ] Dependency vulnerability scanning in CI (planned)

## Contact

- **Security issues**: security@nesyops.ai
- **General questions**: https://github.com/rafaelcontente/AI-EVAL-NeSyOps/discussions
