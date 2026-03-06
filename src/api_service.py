"""Anthropic API service for fetching usage data."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

import requests

from .constants import (
    API_BASE_URL,
    HEADER_INPUT_TOKENS_LIMIT,
    HEADER_INPUT_TOKENS_REMAINING,
    HEADER_INPUT_TOKENS_RESET,
    HEADER_OUTPUT_TOKENS_LIMIT,
    HEADER_OUTPUT_TOKENS_REMAINING,
    HEADER_OUTPUT_TOKENS_RESET,
    HEADER_REQUESTS_LIMIT,
    HEADER_REQUESTS_REMAINING,
    HEADER_REQUESTS_RESET,
    HEADER_TOKENS_LIMIT,
    HEADER_TOKENS_REMAINING,
    HEADER_TOKENS_RESET,
)


@dataclass
class RateLimitInfo:
    """Rate limit information from API headers."""

    requests_limit: int = 0
    requests_remaining: int = 0
    requests_reset: str = ""
    tokens_limit: int = 0
    tokens_remaining: int = 0
    tokens_reset: str = ""
    input_tokens_limit: int = 0
    input_tokens_remaining: int = 0
    input_tokens_reset: str = ""
    output_tokens_limit: int = 0
    output_tokens_remaining: int = 0
    output_tokens_reset: str = ""
    fetched_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @property
    def tokens_used(self) -> int:
        return self.tokens_limit - self.tokens_remaining

    @property
    def input_tokens_used(self) -> int:
        return self.input_tokens_limit - self.input_tokens_remaining

    @property
    def output_tokens_used(self) -> int:
        return self.output_tokens_limit - self.output_tokens_remaining

    @property
    def requests_used(self) -> int:
        return self.requests_limit - self.requests_remaining

    @property
    def usage_percent(self) -> float:
        if self.tokens_limit == 0:
            return 0.0
        return (self.tokens_used / self.tokens_limit) * 100

    def reset_time_remaining(self) -> str:
        """Get human-readable time until reset."""
        if not self.tokens_reset:
            return "N/A"
        try:
            reset_dt = datetime.fromisoformat(self.tokens_reset.replace("Z", "+00:00"))
            now = datetime.now(timezone.utc)
            delta = reset_dt - now
            if delta.total_seconds() <= 0:
                return "곧 재설정"
            total_seconds = int(delta.total_seconds())
            hours, remainder = divmod(total_seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            if hours > 0:
                return f"{hours}시간 {minutes}분"
            elif minutes > 0:
                return f"{minutes}분 {seconds}초"
            else:
                return f"{seconds}초"
        except (ValueError, TypeError):
            return "N/A"

    def taskbar_summary(self) -> str:
        """Summary string for taskbar button title."""
        usage_pct = f"{self.usage_percent:.0f}%"
        reset = self.reset_time_remaining()
        return f"{usage_pct} 사용 | ↻ {reset}"


class AnthropicAPIService:
    """Service to interact with Anthropic API and fetch usage data."""

    def __init__(self, api_key: str):
        self.api_key = api_key

    def validate_key(self) -> tuple[bool, str]:
        """Validate the API key by making a lightweight API call."""
        try:
            response = requests.post(
                f"{API_BASE_URL}/v1/messages",
                headers={
                    "x-api-key": self.api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": "claude-haiku-4-5-20251001",
                    "max_tokens": 1,
                    "messages": [{"role": "user", "content": "hi"}],
                },
                timeout=30,
            )

            if response.status_code == 200:
                return True, "연결 성공"
            elif response.status_code == 401:
                return False, "잘못된 API 키입니다"
            elif response.status_code == 403:
                return False, "API 키 권한이 없습니다"
            elif response.status_code == 429:
                # Rate limited but key is valid
                return True, "연결 성공 (속도 제한 중)"
            else:
                return False, f"API 오류: {response.status_code}"
        except requests.exceptions.Timeout:
            return False, "연결 시간 초과"
        except requests.exceptions.ConnectionError:
            return False, "연결 실패: 네트워크를 확인하세요"
        except Exception as e:
            return False, f"오류: {str(e)}"

    def fetch_usage(self) -> Optional[RateLimitInfo]:
        """Fetch current rate limit / usage info from API headers."""
        try:
            response = requests.post(
                f"{API_BASE_URL}/v1/messages",
                headers={
                    "x-api-key": self.api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": "claude-haiku-4-5-20251001",
                    "max_tokens": 1,
                    "messages": [{"role": "user", "content": "hi"}],
                },
                timeout=30,
            )

            headers = response.headers
            info = RateLimitInfo(
                requests_limit=int(headers.get(HEADER_REQUESTS_LIMIT, 0)),
                requests_remaining=int(headers.get(HEADER_REQUESTS_REMAINING, 0)),
                requests_reset=headers.get(HEADER_REQUESTS_RESET, ""),
                tokens_limit=int(headers.get(HEADER_TOKENS_LIMIT, 0)),
                tokens_remaining=int(headers.get(HEADER_TOKENS_REMAINING, 0)),
                tokens_reset=headers.get(HEADER_TOKENS_RESET, ""),
                input_tokens_limit=int(headers.get(HEADER_INPUT_TOKENS_LIMIT, 0)),
                input_tokens_remaining=int(
                    headers.get(HEADER_INPUT_TOKENS_REMAINING, 0)
                ),
                input_tokens_reset=headers.get(HEADER_INPUT_TOKENS_RESET, ""),
                output_tokens_limit=int(headers.get(HEADER_OUTPUT_TOKENS_LIMIT, 0)),
                output_tokens_remaining=int(
                    headers.get(HEADER_OUTPUT_TOKENS_REMAINING, 0)
                ),
                output_tokens_reset=headers.get(HEADER_OUTPUT_TOKENS_RESET, ""),
            )
            return info

        except Exception:
            return None
