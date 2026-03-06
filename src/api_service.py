"""Local log-based usage tracking service."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

from .log_service import LogManager


@dataclass
class RateLimitInfo:
    """Rate limit information from local logs."""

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


class LocalLogService:
    """Service to manage local usage logs without API calls."""

    def __init__(self, log_file: str):
        self.log_manager = LogManager(log_file)

    def fetch_usage(self) -> Optional[RateLimitInfo]:
        """Fetch current usage info from local logs."""
        try:
            log = self.log_manager.get_usage()
            info = RateLimitInfo(
                requests_limit=log.requests_limit,
                requests_remaining=log.requests_remaining,
                requests_reset=log.reset_time,
                tokens_limit=log.total_tokens_limit,
                tokens_remaining=log.tokens_remaining,
                tokens_reset=log.reset_time,
                input_tokens_limit=log.input_tokens_limit,
                input_tokens_remaining=log.input_tokens_remaining,
                input_tokens_reset=log.reset_time,
                output_tokens_limit=log.output_tokens_limit,
                output_tokens_remaining=log.output_tokens_remaining,
                output_tokens_reset=log.reset_time,
            )
            return info
        except Exception:
            return None

    def add_usage(self, input_tokens: int, output_tokens: int, requests: int = 1) -> None:
        """Record a new API usage entry."""
        self.log_manager.add_entry(input_tokens, output_tokens, requests)

    def set_limits(self, total_tokens: int = 0, input_tokens: int = 0,
                   output_tokens: int = 0, requests: int = 0, reset_time: str = "") -> None:
        """Set rate limits."""
        self.log_manager.set_limits(total_tokens, input_tokens, output_tokens, requests, reset_time)

    def reset(self) -> None:
        """Reset all counters."""
        self.log_manager.reset()
