"""Scan the lab tree for keys, tokens, emails, phone numbers, and card numbers.

Patterns follow the fleet secret scanner. Findings store the file, line, and
rule id. They do not store the matched text.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules"}
EMAIL_OK_DOMAINS = {"example.com", "example.org", "example.net"}

_PRIVATE_KEY = "-----BEGIN " + "(?:RSA |OPENSSH |EC |DSA )?PRIVATE KEY-----"

RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("aws_access_key_id", re.compile("AKIA" + "[0-9A-Z]{16}")),
    ("github_pat", re.compile("ghp_" + "[A-Za-z0-9]{36}")),
    ("github_fine_grained", re.compile("github_pat_" + "[A-Za-z0-9_]{22,}")),
    ("slack_token", re.compile("xox[baprs]-" + "[A-Za-z0-9-]{10,}")),
    ("openai_style_key", re.compile("sk-" + "[A-Za-z0-9]{20,}")),
    ("private_key", re.compile(_PRIVATE_KEY)),
    ("generic_key_assignment", re.compile("key_" + "[A-Za-z0-9]{16}")),
    (
        "assigned_secret",
        re.compile(
            r"(?i)\b(?:password|passwd|api[_-]?key|secret|token)\b\s*[:=]\s*['\"]([^'\"]{12,})['\"]"
        ),
    ),
    (
        "email",
        re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b"),
    ),
    (
        "phone_us",
        re.compile(r"\b(?:\+1[-.\s])?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b"),
    ),
)

_CARD = re.compile(r"\b\d{13,19}\b")


@dataclass
class Finding:
    file: str
    line: int
    rule: str


@dataclass
class ScanReport:
    findings: list[Finding] = field(default_factory=list)
    files_scanned: int = 0


def scan_tree(root: Path) -> ScanReport:
    report = ScanReport()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name not in SKIP_DIRS]
        for name in filenames:
            path = Path(dirpath) / name
            if path.is_symlink():
                continue
            _scan_file(report, root, path)
    return report


def scan_text(name: str, text: str) -> list[Finding]:
    findings: list[Finding] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        findings.extend(_scan_line(name, line_no, line))
    return findings


def _scan_file(report: ScanReport, root: Path, path: Path) -> None:
    try:
        raw = path.read_bytes()
    except OSError:
        return
    if b"\0" in raw[:1024]:
        return
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        report.findings.append(Finding(str(path.relative_to(root)), 0, "non_utf8"))
        return
    report.files_scanned += 1
    report.findings.extend(scan_text(str(path.relative_to(root)), text))


def _scan_line(name: str, line_no: int, line: str) -> list[Finding]:
    findings: list[Finding] = []
    for rule, pattern in RULES:
        for match in pattern.finditer(line):
            if rule == "email" and match.group(1).lower() in EMAIL_OK_DOMAINS:
                continue
            if rule == "assigned_secret" and _placeholder(match.group(1)):
                continue
            findings.append(Finding(name, line_no, rule))
            break
    for match in _CARD.finditer(line):
        if _luhn(match.group(0)):
            findings.append(Finding(name, line_no, "payment_card"))
    return findings


def _placeholder(value: str) -> bool:
    return "${env:" in value or value.startswith("<")


def _luhn(number: str) -> bool:
    digits = [int(char) for char in number]
    total = 0
    for index, digit in enumerate(reversed(digits)):
        if index % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit
    return total % 10 == 0
