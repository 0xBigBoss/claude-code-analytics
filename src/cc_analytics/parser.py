"""Parse Claude Code transcript JSONL files."""

import json
import logging
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

from .models import (
    AssistantMessage,
    ProjectPath,
    SessionId,
    SkillName,
    SkillUsage,
    TokenUsage,
    ToolCall,
    ToolName,
)

logger = logging.getLogger(__name__)

DEFAULT_TRANSCRIPTS_DIR = Path.home() / ".claude" / "projects"


def get_transcript_files(
    transcripts_dir: Path = DEFAULT_TRANSCRIPTS_DIR,
) -> Iterator[Path]:
    """Find all transcript JSONL files."""
    if not transcripts_dir.exists():
        logger.warning("transcripts directory does not exist: %s", transcripts_dir)
        return

    for project_dir in transcripts_dir.iterdir():
        if not project_dir.is_dir():
            continue
        for jsonl_file in project_dir.glob("*.jsonl"):
            yield jsonl_file


def parse_timestamp(ts_str: str) -> datetime:
    """Parse ISO timestamp string to datetime."""
    # Handle various ISO formats
    try:
        return datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
    except ValueError:
        # Fallback for edge cases
        return datetime.now()


def parse_token_usage(usage_data: dict) -> TokenUsage:
    """Parse token usage from message usage field."""
    return TokenUsage(
        input_tokens=usage_data.get("input_tokens", 0),
        output_tokens=usage_data.get("output_tokens", 0),
        cache_creation_input_tokens=usage_data.get("cache_creation_input_tokens", 0),
        cache_read_input_tokens=usage_data.get("cache_read_input_tokens", 0),
    )


def extract_tool_calls(content: list[dict]) -> list[ToolCall]:
    """Extract tool calls from message content."""
    tool_calls = []
    for item in content:
        if item.get("type") == "tool_use":
            tool_calls.append(
                ToolCall(
                    name=ToolName(item.get("name", "")),
                    tool_use_id=item.get("id", ""),
                    input_data=item.get("input", {}),
                )
            )
    return tool_calls


def extract_thinking_length(content: list[dict]) -> int:
    """Extract total thinking block length from message content."""
    total = 0
    for item in content:
        if item.get("type") == "thinking":
            total += len(item.get("thinking", ""))
    return total


def extract_project_from_path(file_path: Path) -> ProjectPath:
    """Extract project path from transcript file path.

    Transcript paths look like:
    ~/.claude/projects/-Users-allen-code-dotfiles/session.jsonl

    We decode the parent directory name back to a path.
    """
    parent_name = file_path.parent.name
    # Replace dashes with slashes, but handle edge cases
    # The format is: -Users-allen-code-dotfiles -> /Users/allen/code/dotfiles
    if parent_name.startswith("-"):
        decoded = parent_name.replace("-", "/")
        return ProjectPath(decoded)
    return ProjectPath(parent_name)


def parse_transcript_file(
    file_path: Path,
) -> Iterator[AssistantMessage]:
    """Parse a single transcript JSONL file and yield assistant messages."""
    project_path = extract_project_from_path(file_path)

    try:
        with open(file_path, encoding="utf-8") as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue

                try:
                    data = json.loads(line)
                except json.JSONDecodeError as err:
                    logger.debug(
                        "invalid JSON at %s:%d: %s", file_path.name, line_num, err
                    )
                    continue

                # Only process assistant messages
                if data.get("type") != "assistant":
                    continue

                message = data.get("message", {})
                if not message:
                    continue

                content = message.get("content", [])
                usage_data = message.get("usage", {})

                yield AssistantMessage(
                    model=message.get("model", "unknown"),
                    timestamp=parse_timestamp(data.get("timestamp", "")),
                    session_id=SessionId(data.get("sessionId", "")),
                    project_path=project_path,
                    usage=parse_token_usage(usage_data),
                    tool_calls=tuple(extract_tool_calls(content)),
                    thinking_length=extract_thinking_length(content),
                )

    except OSError as err:
        logger.warning("failed to read %s: %s", file_path, err)


def extract_skill_usages(messages: Iterator[AssistantMessage]) -> Iterator[SkillUsage]:
    """Extract Skill tool usages from assistant messages."""
    for msg in messages:
        for tool_call in msg.tool_calls:
            if tool_call.name == "Skill":
                skill_name = tool_call.input_data.get("skill", "")
                if skill_name:
                    yield SkillUsage(
                        skill_name=SkillName(skill_name),
                        timestamp=msg.timestamp,
                        session_id=msg.session_id,
                        project_path=msg.project_path,
                    )


def parse_all_transcripts(
    transcripts_dir: Path = DEFAULT_TRANSCRIPTS_DIR,
) -> Iterator[AssistantMessage]:
    """Parse all transcript files and yield assistant messages."""
    for file_path in get_transcript_files(transcripts_dir):
        yield from parse_transcript_file(file_path)
