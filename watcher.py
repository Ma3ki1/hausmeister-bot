"""
watcher.py
----------
Live-Watcher fuer den Hausmeister-Bot.

Prueft alle N Sekunden den Mail-Eingang und verarbeitet neue Mails.
Ideal fuer die Praesentation: lass watcher.py laufen und schick aus deinem
Handy eine Mail an die Bot-Adresse - innerhalb von ein paar Sekunden
kommt die Antwort.

Stoppen mit Strg+C.

Aufruf:
    python3 watcher.py           # Standard: alle 15 s
    python3 watcher.py 30        # alle 30 s
"""

from __future__ import annotations

import sys
import time
from datetime import datetime

from rich.console import Console

import main_live

console = Console()


def main(intervall: int = 15) -> None:
    console.print(f"[bold cyan]Watcher gestartet[/bold cyan] - "
                  f"prueft alle {intervall} Sekunden auf neue Mails. "
                  f"(Strg+C zum Stoppen)\n")
    durchlauf = 0
    while True:
        durchlauf += 1
        ts = datetime.now().strftime("%H:%M:%S")
        console.rule(f"[grey50]Durchlauf #{durchlauf} - {ts}[/grey50]")
        try:
            stats = main_live.run_once()
            if not stats:
                console.print("[grey50](keine Verbindung)[/grey50]")
            elif stats.get("gesamt", 0) == 0:
                console.print("[grey50](keine neuen Mails)[/grey50]")
        except KeyboardInterrupt:
            raise
        except Exception as e:
            console.print(f"[red]Fehler:[/red] {e}")
        try:
            time.sleep(intervall)
        except KeyboardInterrupt:
            console.print("\n[bold]Watcher gestoppt.[/bold]")
            return


if __name__ == "__main__":
    sek = 15
    if len(sys.argv) > 1:
        try:
            sek = int(sys.argv[1])
        except ValueError:
            pass
    try:
        main(sek)
    except KeyboardInterrupt:
        console.print("\n[bold]Watcher gestoppt.[/bold]")
