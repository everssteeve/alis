from datetime import date, timedelta
from pathlib import Path

import pytest
from click.testing import CliRunner

import alis.commands.briefing as briefing
import alis.config as config
import alis.cycle as cycle
from alis.cli import main
from alis.cycle import CycleState, CycleStateError


@pytest.fixture
def corpus(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    for name in ("SIGNALS_INBOX", "SIGNALS_SCORED", "HYPOTHESES_PENDING", "HYPOTHESES_DEFERRED"):
        directory = tmp_path / name
        directory.mkdir()
        monkeypatch.setattr(config, name, directory)
        monkeypatch.setattr(briefing, name, directory)
    monkeypatch.setattr(config, "BRIEFINGS", tmp_path / "BRIEFINGS")
    monkeypatch.setattr(briefing, "BRIEFINGS", tmp_path / "BRIEFINGS")
    return tmp_path


def use_cycle(monkeypatch: pytest.MonkeyPatch, days: int) -> CycleState:
    state = CycleState(next_cycle=date.today() + timedelta(days=days))
    monkeypatch.setattr(cycle, "load_state", lambda: state)
    monkeypatch.setattr(briefing, "load_state", lambda: state)
    return state


def test_briefing_date_is_three_days_before_the_cycle() -> None:
    assert CycleState(next_cycle=date(2027, 1, 12)).briefing_date == date(2027, 1, 9)


def test_status_shows_the_fixed_cadence_date(
    corpus: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    state = use_cycle(monkeypatch, 17)
    result = CliRunner().invoke(main, ["status"])
    assert result.exit_code == 0
    assert state.next_cycle.isoformat() in result.output
    assert "lune" not in result.output


@pytest.mark.parametrize(("days", "recommended"), [(17, False), (3, True), (0, True)])
def test_status_recommends_briefing_only_when_it_is_time(
    corpus: Path, monkeypatch: pytest.MonkeyPatch, days: int, recommended: bool
) -> None:
    use_cycle(monkeypatch, days)
    (corpus / "HYPOTHESES_PENDING" / "HYP-2026-12-001.md").write_text("x", encoding="utf-8")
    result = CliRunner().invoke(main, ["status"])
    assert ("alis briefing" in result.output) is recommended


def test_status_reports_a_missing_state(corpus: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def missing() -> CycleState:
        raise CycleStateError("État du cycle absent")

    monkeypatch.setattr(cycle, "load_state", missing)
    result = CliRunner().invoke(main, ["status"])
    assert result.exit_code == 1
    assert "État du cycle absent" in result.output


def test_briefing_targets_the_scheduled_cycle(
    corpus: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    state = use_cycle(monkeypatch, 17)
    assert briefing.run_briefing(dry_run=True) is None
    assert f"cycle {state.next_cycle.isoformat()}" in capsys.readouterr().out
