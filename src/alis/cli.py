"""CLI principal ALIS — AIAD Lunar Intelligence System."""

from pathlib import Path

import click
from rich.console import Console

console = Console()


@click.group()
@click.version_option(version="0.1.0", prog_name="alis")
def main() -> None:
    """ALIS — AIAD Lunar Intelligence System.

    Automatisation du cycle d'évolution du framework AIAD (cadence fixe de 28 jours).
    """
    pass


# ── Phase 3 — Briefing ────────────────────────────────────────────────────────

@main.command()
@click.option("--dry-run", is_flag=True, help="Simule sans appel API ni écriture fichier")
@click.option("--force", is_flag=True, help="Regénère même si le briefing existe déjà")
def briefing(dry_run: bool, force: bool) -> None:
    """Génère le briefing du prochain cycle (idéalement à J-3).

    Lit les hypothèses pending/ et deferred/, appelle Claude,
    écrit briefings/BRIEFING-YYYY-MM-DD.md.
    """
    from .commands.briefing import run_briefing
    run_briefing(dry_run=dry_run, force=force)


# ── Phase 2 — Score ───────────────────────────────────────────────────────────

@main.command()
@click.option("--dry-run", is_flag=True, help="Liste les signaux sans les scorer")
def score(dry_run: bool) -> None:
    """Score les signaux de signals/inbox/ et génère les hypothèses.

    Chaque signal est analysé par Claude sur 4 dimensions (fréquence,
    impact, urgence, complexité). Les signaux ≥ 12/20 génèrent une
    hypothèse dans hypotheses/pending/.
    """
    from .commands.score import run_score
    run_score(dry_run=dry_run)


# ── Phase 3 bis — Decide (délégation permanente du Gardien) ──────────────────

@main.command()
@click.option("--cycle", default=None, help="Date du cycle YYYY-MM-DD (défaut : cycle courant)")
@click.option("--dry-run", is_flag=True, help="Affiche les décisions sans écrire le fichier")
@click.option("--json", "as_json", is_flag=True, help="Sortie JSON (pour les routines)")
def decide(cycle: str | None, dry_run: bool, as_json: bool) -> None:
    """Applique la règle de décision automatique (GO si score > 14/20).

    Écrit decisions/DECISIONS-YYYY-MM-DD.json, à appliquer avec `alis validate`.
    Les décisions explicites du Gardien (decisions/OVERRIDES-YYYY-MM-DD.json)
    priment sur la règle.
    """
    from .commands.decide import run_decide
    from .cycle import load_state

    run_decide(cycle or load_state().next_cycle.isoformat(), dry_run=dry_run, as_json=as_json)


# ── Cadence du cycle (28 jours) ───────────────────────────────────────────────

@main.command("cycle-init")
@click.option("--next", "next_cycle", required=True, help="Date du prochain cycle YYYY-MM-DD")
@click.option("--last", "last_cycle", default=None, help="Date du dernier cycle arbitré")
def cycle_init(next_cycle: str, last_cycle: str | None) -> None:
    """Initialise (ou recale) l'état du cycle."""
    from datetime import date

    from .cycle import CycleState, CycleStateError, load_state, save_state

    try:
        state = load_state()
        state.next_cycle = date.fromisoformat(next_cycle)
    except CycleStateError:
        state = CycleState(next_cycle=date.fromisoformat(next_cycle))
    if last_cycle:
        state.last_cycle = date.fromisoformat(last_cycle)
    save_state(state)
    console.print(
        f"Prochain cycle : [cyan]{state.next_cycle}[/cyan] (cadence {state.cadence_days} jours)"
    )


@main.command("cycle-status")
def cycle_status() -> None:
    """Affiche la date du prochain cycle (format stable, lisible par les routines)."""
    from datetime import date

    from .cycle import load_state

    state = load_state()
    today = date.today()
    print(f"next_cycle={state.next_cycle.isoformat()}")
    print(f"days_until={state.days_until(today)}")
    print(f"due={'yes' if state.is_due(today) else 'no'}")
    print(f"cadence_days={state.cadence_days}")
    print(f"last_cycle={state.last_cycle.isoformat() if state.last_cycle else ''}")


@main.command("cycle-advance")
@click.option("--outcome", required=True, help="Résultat du cycle clos (released, no-go, ...)")
@click.option("--detail", default="", help="Détail libre (versions publiées, ...)")
def cycle_advance(outcome: str, detail: str) -> None:
    """Clôt le cycle courant et planifie le suivant (cadence fixe)."""
    from datetime import date

    from .cycle import advance, load_state, save_state

    state = advance(load_state(), date.today(), outcome, detail)
    save_state(state)
    print(f"next_cycle={state.next_cycle.isoformat()}")


# ── Phase 4 — Validate ────────────────────────────────────────────────────────

@main.command()
@click.argument("decisions_file", type=click.Path(exists=True, path_type=Path))
@click.option("--dry-run", is_flag=True, help="Simule sans déplacer les fichiers")
def validate(decisions_file: Path, dry_run: bool) -> None:
    """Applique les décisions Guardian et clôture le cycle.

    DECISIONS_FILE : chemin vers DECISIONS-YYYY-MM-DD.json
    avec les décisions GO / NO GO / DEFER pour chaque hypothèse.

    Exemple :
        alis validate DECISIONS-2026-05-01.json
    """
    from .commands.validate import run_validate
    run_validate(decisions_file=decisions_file, dry_run=dry_run)


# ── Phase 1 — Collect ─────────────────────────────────────────────────────────

@main.command()
@click.option("--dry-run", is_flag=True, help="Liste les sources sans collecter")
@click.option(
    "--source",
    "sources",
    multiple=True,
    help="ID(s) de source à activer (répétable). Défaut : toutes.",
)
def collect(dry_run: bool, sources: tuple[str, ...]) -> None:
    """Collecte les signaux depuis la WATCHLIST et les sources RSS/web.

    Les signaux pertinents sont écrits dans signals/inbox/ au format
    SIG-YYYY-MM-NNN.md, prêts pour `alis score`.
    """
    from .commands.collect import run_collect
    run_collect(dry_run=dry_run, sources_override=list(sources) if sources else None)


# ── Phase 5 — Release ─────────────────────────────────────────────────────────

@main.command()
@click.option("--cycle", default=None, help="Date du cycle YYYY-MM-DD (défaut : aujourd'hui)")
@click.option("--dry-run", is_flag=True, help="Liste les hypothèses sans générer")
def release(cycle: str | None, dry_run: bool) -> None:
    """Génère les artifacts de communication post-cycle.

    Produit : RELEASE, LINKEDIN, DISCORD, THREAD-X dans releases/.
    Tous les contenus doivent être validés par le Gardien avant publication.
    """
    from .commands.release import run_release
    run_release(cycle=cycle, dry_run=dry_run)


# ── Commandes utilitaires ─────────────────────────────────────────────────────

@main.command()
def status() -> None:
    """Affiche l'état courant du cycle ALIS."""
    from datetime import date

    from .config import (
        BRIEFINGS,
        HYPOTHESES_DEFERRED,
        HYPOTHESES_PENDING,
        SIGNALS_INBOX,
        SIGNALS_SCORED,
    )
    from .cycle import CycleStateError, load_state

    try:
        state = load_state()
    except CycleStateError as exc:
        raise click.ClickException(str(exc)) from exc
    today = date.today()
    days_to_cycle = state.days_until(today)
    days_to_briefing = (state.briefing_date - today).days

    console.print("\n[bold]ALIS Status[/bold]")
    console.print(
        f"Prochain cycle       : [cyan]{state.next_cycle}[/cyan] ({days_to_cycle:+d} jours)"
    )
    console.print(
        f"Date idéale briefing : [cyan]{state.briefing_date}[/cyan] ({days_to_briefing:+d} jours)"
    )
    console.print()

    def count_files(path, pattern="*.md"):
        if not path.exists():
            return 0
        return len(list(path.glob(pattern)))

    console.print("[bold]Signaux[/bold]")
    console.print(f"  inbox/  : {count_files(SIGNALS_INBOX, 'SIG-*.md')}")
    console.print(f"  scored/ : {count_files(SIGNALS_SCORED, 'SIG-*.md')}")
    console.print()
    console.print("[bold]Hypothèses[/bold]")
    console.print(f"  pending/  : {count_files(HYPOTHESES_PENDING, 'HYP-*.md')}")
    console.print(f"  deferred/ : {count_files(HYPOTHESES_DEFERRED, 'HYP-*.md')}")
    console.print()
    console.print("[bold]Briefings[/bold]")
    console.print(f"  {count_files(BRIEFINGS, 'BRIEFING-*.md')} généré(s)")
    console.print()

    # Recommandation d'action
    inbox_count = count_files(SIGNALS_INBOX, 'SIG-*.md')
    scored_count = count_files(SIGNALS_SCORED, 'SIG-*.md')
    pending_count = count_files(HYPOTHESES_PENDING, 'HYP-*.md')

    action = "[bold yellow]→ Action recommandée :[/bold yellow]"
    if inbox_count > 0:
        console.print(f"{action} alis score ({inbox_count} signaux à traiter)")
    elif scored_count > 0 and pending_count == 0:
        console.print(f"{action} alis score (re-run pour générer hypothèses)")
    elif pending_count > 0 and days_to_briefing <= 0:
        console.print(f"{action} alis briefing ({pending_count} hypothèses prêtes)")
    elif pending_count > 0:
        console.print(
            f"[dim]{pending_count} hypothèses prêtes ; briefing à partir du "
            f"{state.briefing_date}.[/dim]"
        )
    elif days_to_cycle <= 7:
        console.print(f"{action} alis collect (cycle dans 7 jours ou moins)")
    else:
        console.print("[dim]Aucune action urgente.[/dim]")
