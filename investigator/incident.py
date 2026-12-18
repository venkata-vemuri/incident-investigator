"""Load a simulated incident: an alert, logs, metrics, recent deploys and the known root cause."""
import json
from dataclasses import dataclass, field
from pathlib import Path

SCENARIOS_DIR = Path(__file__).resolve().parent.parent / "scenarios"


@dataclass
class Incident:
    id: str
    title: str
    alert: str
    logs: list = field(default_factory=list)
    metrics: dict = field(default_factory=dict)
    deploys: list = field(default_factory=list)
    root_cause: dict = field(default_factory=dict)


def load_incident(path) -> Incident:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return Incident(**data)


def all_scenarios(directory=SCENARIOS_DIR) -> list:
    return sorted(Path(directory).glob("*.json"))
