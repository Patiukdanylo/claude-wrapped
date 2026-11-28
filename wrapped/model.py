"""The normalised data every metric reads. Readers fill it, metrics never touch raw files."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from functools import cached_property


@dataclass(frozen=True)
class Prompt:
    """One line of history.jsonl. `text` is cleaned and stays in memory only."""
    when: datetime
    text: str
    kind: str  # prompt | command | shell
    images: int
    pasted_lines: int
    project: str
    session: str
    source: str

    @property
    def words(self) -> int:
        return len(self.text.split())


@dataclass
class TurnPrompt:
    """A typed prompt as seen in a session transcript (no text kept)."""
    uuid: str
    when: datetime
    words: int
    images: int
    fix: bool = False  # reads as a correction ("still broken"); the text itself is not kept


@dataclass
class Reply:
    """One assistant message, merged across its streamed lines."""
    id: str
    when: datetime
    model: str
    tools: list[str] = field(default_factory=list)
    words: int = 0
    output_tokens: int = 0
    context_tokens: int = 0
    agrees: bool = False  # said "you're right" or similar; the reply text is not kept


@dataclass
class Session:
    id: str
    source: str
    project: str
    prompts: list[TurnPrompt] = field(default_factory=list)
    replies: list[Reply] = field(default_factory=list)
    interrupts: int = 0
    tool_results: int = 0
    tool_errors: int = 0
    modes: dict[str, int] = field(default_factory=dict)


@dataclass
class Dataset:
    prompts: list[Prompt]
    sessions: list[Session]
    sources: list[str]
    now: datetime

    @cached_property
    def typed(self) -> list[Prompt]:
        """Prompts a person typed: no slash commands, no shell lines, not empty."""
        return [p for p in self.prompts if p.kind == "prompt" and (p.text or p.images)]
