"""Application constants."""

APP_NAME = "Claude Usage Widget"
APP_VERSION = "1.0.0"
KEYRING_SERVICE = "claude-usage-widget"
KEYRING_USERNAME = "api-key"

# API polling interval in milliseconds (5 minutes)
POLL_INTERVAL_MS = 5 * 60 * 1000

# Anthropic API base URL
API_BASE_URL = "https://api.anthropic.com"

# Rate limit header keys
HEADER_REQUESTS_LIMIT = "anthropic-ratelimit-requests-limit"
HEADER_REQUESTS_REMAINING = "anthropic-ratelimit-requests-remaining"
HEADER_REQUESTS_RESET = "anthropic-ratelimit-requests-reset"
HEADER_TOKENS_LIMIT = "anthropic-ratelimit-tokens-limit"
HEADER_TOKENS_REMAINING = "anthropic-ratelimit-tokens-remaining"
HEADER_TOKENS_RESET = "anthropic-ratelimit-tokens-reset"
HEADER_INPUT_TOKENS_LIMIT = "anthropic-ratelimit-input-tokens-limit"
HEADER_INPUT_TOKENS_REMAINING = "anthropic-ratelimit-input-tokens-remaining"
HEADER_INPUT_TOKENS_RESET = "anthropic-ratelimit-input-tokens-reset"
HEADER_OUTPUT_TOKENS_LIMIT = "anthropic-ratelimit-output-tokens-limit"
HEADER_OUTPUT_TOKENS_REMAINING = "anthropic-ratelimit-output-tokens-remaining"
HEADER_OUTPUT_TOKENS_RESET = "anthropic-ratelimit-output-tokens-reset"
