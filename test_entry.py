"""Tests for the smart-fridge one-liner entry."""

import subprocess
import sys
from pathlib import Path

import main

PROFANITY = ("damn", "hell", "shit", "fuck", "bitch", "asshole", "bastard")


def test_length_gate():
    line = main.select_line()
    assert 1 <= len(line) <= 180
    assert line.strip()


def test_exactly_one_sentence():
    line = main.select_line()
    terminal = [ch for ch in line if ch in ".!?"]
    assert len(terminal) == 1
    assert line[-1] in ".!?"


def test_premise_present():
    line = main.select_line().lower()
    assert "2 am" in line
    assert "fourth opening" in line
    assert "family group chat" in line


def test_family_friendly():
    line = main.select_line().lower()
    for word in PROFANITY:
        assert word not in line


def test_deterministic_selection():
    assert main.select_line() == main.select_line()


def test_written_file_content(tmp_path):
    target = tmp_path / "entry.txt"
    written = main.write_entry(main.select_line(), path=target)
    assert written == target
    content = target.read_text(encoding="utf-8")
    assert content.strip() == main.select_line()
    assert len(content.strip()) <= 180


def test_all_candidates_validated():
    # Every shipped candidate is checked; the winner must be clean.
    assert main.validate_candidate(main.select_line()) == []


def test_utf8_encodable():
    raw = main.select_line().encode("utf-8")
    assert raw.decode("utf-8") == main.select_line()


def test_unwritable_output_falls_back(tmp_path, monkeypatch):
    # A path whose parent is a regular file can never be created;
    # write_entry must fall back instead of crashing.
    blocker = tmp_path / "blocker"
    blocker.write_text("not a directory", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    written = main.write_entry(main.select_line(),
                               path=blocker / "entry.txt")
    assert written == main.FALLBACK_PATH
    assert (tmp_path / "entry.txt").read_text(
        encoding="utf-8").strip() == main.select_line()


def test_program_runs_and_prints_line():
    here = Path(__file__).parent
    result = subprocess.run(
        [sys.executable, "main.py"], cwd=here,
        capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0
    assert result.stdout.strip() == main.select_line()
