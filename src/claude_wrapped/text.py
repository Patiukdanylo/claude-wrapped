"""Text helpers shared by readers and metrics. Nothing here stores or prints prompt text."""
from __future__ import annotations

import re

PLACEHOLDER = re.compile(r"\[(?:Pasted text|Image)[^\]]*\]")
IMAGE = re.compile(r"\[Image #\d+\]")
PASTED = re.compile(r"\[Pasted text #\d+ \+(\d+) lines\]")
COMMAND = re.compile(r"/[\w:.-]+")
WORD = re.compile(r"[a-z][a-z']+")
# User records in transcripts that the harness wrote, not the person.
NOT_TYPED = ("<command-name>", "<command-message>", "<command-args>", "<local-command", "Caveat:",
             "<bash-", "<task-notification", "<system-reminder", "[Request interrupted")


def clean(text: str) -> str:
    """Drop [Image #n] and [Pasted text #n] placeholders."""
    return PLACEHOLDER.sub("", text).strip()


def count_images(text: str) -> int:
    return len(IMAGE.findall(text))


def pasted_lines(text: str) -> int:
    return sum(int(n) for n in PASTED.findall(text))


def kind_of(raw: str) -> str:
    """'command' for /slash commands, 'shell' for !bash, else 'prompt'."""
    s = raw.strip()
    if s.startswith("!"):
        return "shell"
    if s.startswith("/") and COMMAND.fullmatch(s.split()[0]):
        return "command"
    return "prompt"


def is_typed(text: str, images: int = 0) -> bool:
    s = text.strip()
    if not s:
        return images > 0
    return not s.startswith(NOT_TYPED)


def tokens(text: str) -> list[str]:
    return WORD.findall(text.lower())
