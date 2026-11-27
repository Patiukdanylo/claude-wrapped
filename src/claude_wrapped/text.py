"""Text helpers shared by readers and metrics. Nothing here stores or prints prompt text."""
from __future__ import annotations

import re

PLACEHOLDER = re.compile(r"\[(?:Pasted text|Image)[^\]]*\]")
IMAGE = re.compile(r"\[Image #\d+\]")
PASTED = re.compile(r"\[Pasted text #\d+ \+(\d+) lines\]")
COMMAND = re.compile(r"/[\w:.-]+")
WORD = re.compile(r"[a-z][a-z']+")
CORRECTION = re.compile(r"\b(still|again|doesn'?t|didn'?t|not working|wrong|broken|i said|i told you|not what)\b", re.I)
AGREE = re.compile(r"\b(you'?re (absolutely |completely |totally )?right|you are (absolutely |completely )?right|my mistake|good catch)\b", re.I)
SCRIPTS = {"Cyrillic": re.compile(r"[\u0400-\u04ff]"), "CJK": re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af]"),
           "Arabic": re.compile(r"[\u0600-\u06ff]"), "Greek": re.compile(r"[\u0370-\u03ff]"),
           "Hebrew": re.compile(r"[\u0590-\u05ff]"), "Devanagari": re.compile(r"[\u0900-\u097f]")}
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


def is_fix(text: str) -> bool:
    return bool(CORRECTION.search(text))


def script_of(text: str) -> str | None:
    """The first non-Latin script found in the text, if any."""
    return next((name for name, rx in SCRIPTS.items() if rx.search(text)), None)


def tokens(text: str) -> list[str]:
    return WORD.findall(text.lower())
