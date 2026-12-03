"""Entry point for Flow Launcher (JSON-RPC, Python).

Flow starts this script with one argument: a JSON request such as
{"method": "query", "parameters": ["kerst"]}. The answer is written to stdout.
"""
import json
import sys
from pathlib import Path

PLUGIN_DIR = Path(__file__).resolve().parent
# Flow's embedded Python does not add the script folder to sys.path by itself.
sys.path.insert(0, str(PLUGIN_DIR))

from schoolholidays.flow import FlowPlugin  # noqa: E402


def main() -> None:
    request = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {"method": "query", "parameters": [""]}
    response = FlowPlugin(PLUGIN_DIR).handle(request)
    if response is not None:
        sys.stdout.write(json.dumps(response))  # ASCII-escaped, so no encoding issues


if __name__ == "__main__":
    main()
