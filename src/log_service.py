"""Local log management for Claude API usage tracking."""

import json
from dataclasses import dataclass, asdict, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


@dataclass
class LogEntry:
    """A single usage log entry."""
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    input_tokens: int = 0
    output_tokens: int = 0
    requests: int = 0

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


@dataclass
class UsageLog:
    """Accumulated usage statistics."""
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    total_requests: int = 0
    total_tokens_limit: int = 0
    input_tokens_limit: int = 0
    output_tokens_limit: int = 0
    requests_limit: int = 0
    reset_time: str = ""
    entries: list = field(default_factory=list)
    last_updated: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @property
    def total_tokens_used(self) -> int:
        return self.total_input_tokens + self.total_output_tokens

    @property
    def tokens_remaining(self) -> int:
        return max(0, self.total_tokens_limit - self.total_tokens_used)

    @property
    def input_tokens_remaining(self) -> int:
        return max(0, self.input_tokens_limit - self.total_input_tokens)

    @property
    def output_tokens_remaining(self) -> int:
        return max(0, self.output_tokens_limit - self.total_output_tokens)

    @property
    def requests_remaining(self) -> int:
        return max(0, self.requests_limit - self.total_requests)

    @property
    def usage_percent(self) -> float:
        if self.total_tokens_limit == 0:
            return 0.0
        return (self.total_tokens_used / self.total_tokens_limit) * 100

    def reset_time_remaining(self) -> str:
        """Get human-readable time until reset."""
        if not self.reset_time:
            return "N/A"
        try:
            reset_dt = datetime.fromisoformat(self.reset_time.replace("Z", "+00:00"))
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


class LogManager:
    """Manages local usage logs."""

    def __init__(self, log_file: str):
        """Initialize with a log file path."""
        self.log_file = Path(log_file)
        self.usage_log = self._load_or_create_log()

    def _load_or_create_log(self) -> UsageLog:
        """Load existing log or create a new one."""
        if self.log_file.exists():
            try:
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                return UsageLog(**data)
            except (json.JSONDecodeError, TypeError):
                return UsageLog()
        return UsageLog()

    def save(self) -> None:
        """Save log to file."""
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        data = asdict(self.usage_log)
        data['last_updated'] = datetime.now(timezone.utc).isoformat()
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def add_entry(self, input_tokens: int, output_tokens: int, requests: int = 1) -> None:
        """Add a new usage entry."""
        entry = LogEntry(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            requests=requests
        )
        self.usage_log.entries.append(asdict(entry))
        self.usage_log.total_input_tokens += input_tokens
        self.usage_log.total_output_tokens += output_tokens
        self.usage_log.total_requests += requests
        self.save()

    def set_limits(self, total_tokens: int = 0, input_tokens: int = 0,
                   output_tokens: int = 0, requests: int = 0, reset_time: str = "") -> None:
        """Set the rate limits."""
        if total_tokens > 0:
            self.usage_log.total_tokens_limit = total_tokens
        if input_tokens > 0:
            self.usage_log.input_tokens_limit = input_tokens
        if output_tokens > 0:
            self.usage_log.output_tokens_limit = output_tokens
        if requests > 0:
            self.usage_log.requests_limit = requests
        if reset_time:
            self.usage_log.reset_time = reset_time
        self.save()

    def reset(self) -> None:
        """Reset all usage counters."""
        self.usage_log = UsageLog()
        self.save()

    def get_usage(self) -> UsageLog:
        """Get current usage log."""
        return self.usage_log
