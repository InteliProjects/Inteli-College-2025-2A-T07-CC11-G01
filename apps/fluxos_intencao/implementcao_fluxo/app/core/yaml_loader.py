import yaml
from pathlib import Path

FLOW_FILE = Path(__file__).parent.parent / "flows" / "flow.yaml"

def load_flows():
    with open(FLOW_FILE, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

flows = load_flows()
