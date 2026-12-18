"""Usage: python -m investigator.cli scenarios/bad_deploy.json"""
import sys

from investigator.agent import investigate
from investigator.incident import load_incident
from investigator.llm import make_client, model_name


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        raise SystemExit("usage: python -m investigator.cli scenarios/<name>.json")
    incident = load_incident(argv[0])
    report = investigate(incident, make_client(), model_name())
    print(report.text)


if __name__ == "__main__":
    main()
