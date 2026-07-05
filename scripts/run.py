#!/usr/bin/env python3
import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from automation.config import SAPAutomationConfig
from automation.engine import SAPAutomationEngine


def run_once():
    config = SAPAutomationConfig()
    engine = SAPAutomationEngine(config)
    results = engine.process_requisitions()

    print(f"\n{'='*60}")
    print(f"Execution complete - {len(results)} actions logged:")
    print(f"{'='*60}")
    for entry in results:
        print(f"  [{entry['action']}] {entry['system']}:{entry['reference']}")
        print(f"    {entry['detail']}")
    print(f"{'='*60}")


def run_watch(interval: int = 120):
    print(f"Starting SAP PO Automation in watch mode (every {interval}s)...")
    while True:
        run_once()
        print(f"\nNext run in {interval}s...\n")
        time.sleep(interval)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "once"

    if mode == "once":
        run_once()
    elif mode == "watch":
        interval = int(sys.argv[2]) if len(sys.argv) > 2 else 120
        run_watch(interval)
    else:
        print(f"Usage: python {sys.argv[0]} [once|watch]")
        sys.exit(1)
