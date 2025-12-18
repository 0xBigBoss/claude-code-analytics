"""Data models for Claude Code transcript analysis."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal, NewType

# Domain primitives
SessionId = NewType("SessionId", str)
ProjectPath = NewType("ProjectPath", str)
ToolName = NewType("ToolName", str)
SkillName = NewType("SkillName", str)


@dataclass(frozen=True)
class TokenUsage:
    """Token usage statistics from a single API call."""

    input_tokens: int
    output_tokens: int
    cache_creation_input_tokens: int = 0
    cache_read_input_tokens: int = 0

    @property
    def total_input(self) -> int:
        """Total input tokens including cache operations."""
        return self.input_tokens + self.cache_creation_input_tokens + self.cache_read_input_tokens

    @property
    def cache_hit_rate(self) -> float:
        """Ratio of cache reads to total cache operations."""
        total_cache = self.cache_creation_input_tokens + self.cache_read_input_tokens
        if total_cache == 0:
            return 0.0
        return self.cache_read_input_tokens / total_cache


@dataclass(frozen=True)
class ToolCall:
    """A single tool invocation."""

    name: ToolName
    tool_use_id: str
    input_data: dict = field(default_factory=dict)


@dataclass(frozen=True)
class SkillUsage:
    """A Skill tool invocation with metadata."""

    skill_name: SkillName
    timestamp: datetime
    session_id: SessionId
    project_path: ProjectPath


@dataclass(frozen=True)
class AssistantMessage:
    """An assistant message from a transcript."""

    model: str
    timestamp: datetime
    session_id: SessionId
    project_path: ProjectPath
    usage: TokenUsage
    tool_calls: tuple[ToolCall, ...] = ()
    thinking_length: int = 0


@dataclass(frozen=True)
class TranscriptEntry:
    """A single entry from a transcript JSONL file."""

    type: Literal["user", "assistant", "summary", "file-history-snapshot"]
    timestamp: datetime
    session_id: SessionId
    project_path: ProjectPath
    raw_data: dict = field(default_factory=dict)


@dataclass(frozen=True)
class SkillStats:
    """Aggregated statistics for a single skill."""

    skill_name: SkillName
    total_uses: int
    projects: frozenset[ProjectPath] = frozenset()
    first_used: datetime | None = None
    last_used: datetime | None = None


@dataclass(frozen=True)
class AnalyticsSummary:
    """Summary of analytics across all transcripts."""

    total_sessions: int
    total_messages: int
    skill_stats: tuple[SkillStats, ...] = ()
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    overall_cache_hit_rate: float = 0.0
