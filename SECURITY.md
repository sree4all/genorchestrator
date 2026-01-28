# Security Policy

## Supported Versions

We provide security updates for the following versions:

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |

## Reporting a Vulnerability

We take security vulnerabilities seriously. If you discover a security vulnerability, please follow these steps:

### 1. **Do NOT** create a public GitHub issue

Security vulnerabilities should be reported privately to protect users.

### 2. Email Security Team

Create a private security advisory on GitHub: [GitHub Security Advisory](https://github.com/sree4all/genorchestrator/security/advisories/new)

Include the following information:
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

### 3. Response Timeline

- **Initial Response**: Within 48 hours
- **Status Update**: Within 7 days
- **Fix Timeline**: Depends on severity (typically 30-90 days)

### 4. Disclosure Policy

- We will acknowledge receipt of your report
- We will keep you informed of the progress
- We will credit you in the security advisory (if desired)
- We will coordinate public disclosure after a fix is available

## Security Best Practices

### For Users

1. **API Keys**: Never commit API keys to version control
2. **Encryption Keys**: Use strong, unique encryption keys in production
3. **Network Security**: Use HTTPS in production
4. **Access Control**: Regularly rotate API keys
5. **Updates**: Keep GenOrchestrator updated to the latest version
6. **Database**: Use strong passwords and restrict access
7. **Redis**: Enable authentication in production

### For Developers

1. **Dependencies**: Regularly update dependencies
2. **Secrets**: Never hardcode secrets
3. **Input Validation**: Always validate user input
4. **SQL Injection**: Use parameterized queries (SQLAlchemy handles this)
5. **Rate Limiting**: Enable rate limiting in production
6. **Logging**: Don't log sensitive information
7. **Error Messages**: Don't expose internal details in error messages

## Known Security Considerations

### Current Security Features

- ✅ API key authentication
- ✅ Encrypted provider API keys in database
- ✅ Rate limiting per API key
- ✅ Input validation via Pydantic
- ✅ SQL injection protection via SQLAlchemy
- ✅ CORS configuration
- ✅ Secure password hashing (SHA-256)

### Areas for Improvement

- [ ] OAuth2/JWT token support
- [ ] API key rotation mechanism
- [ ] Audit log encryption
- [ ] Request signing
- [ ] IP whitelisting
- [ ] Advanced rate limiting strategies
- [ ] Security headers middleware

## Security Updates

Security updates will be released as patch versions (e.g., 0.1.1, 0.1.2) and will be announced in:

- GitHub Security Advisories
- Release notes
- CHANGELOG.md

## Responsible Disclosure

We appreciate responsible disclosure of security vulnerabilities. We will:

- Work with you to understand and resolve the issue
- Credit you in security advisories (if desired)
- Not take legal action against security researchers who follow this policy

## Contact

For security concerns, please create a private security advisory on GitHub: [GitHub Security Advisory](https://github.com/sree4all/genorchestrator/security/advisories/new)

For general questions, use [GitHub Discussions](https://github.com/sree4all/genorchestrator/discussions).

---

**Thank you for helping keep GenOrchestrator secure!**
