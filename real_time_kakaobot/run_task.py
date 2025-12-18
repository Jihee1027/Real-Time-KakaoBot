#!/usr/bin/env python3
"""
Task runner script - allows running individual tasks from anywhere
Usage: py run_task.py <task_name>
Examples:
  py run_task.py rollpress
  py run_task.py bobbin
  py run_task.py nnd_b1
"""

import sys
import argparse
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.task.rollpress_task import RollpressTask
from src.task.bobbin_task import BobbinTask
from src.task.nnd_b1_task import NndB1Task
from src.task.nnd_b2_task import NndB2Task
from src.task.coater_b1_task import CoaterB1Task
from src.task.coater_b2_task import CoaterB2Task


TASK_MAP = {
    'rollpress': RollpressTask,
    'bobbin': BobbinTask,
    'nnd_b1': NndB1Task,
    'nnd_b2': NndB2Task,
    'coater_b1': CoaterB1Task,
    'coater_b2': CoaterB2Task,
}


def main():
    parser = argparse.ArgumentParser(
        description='Run individual Kakao bot tasks',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f'Available tasks: {", ".join(TASK_MAP.keys())}'
    )
    parser.add_argument(
        'task',
        nargs='?',
        help='Task to run'
    )
    
    args = parser.parse_args()
    
    if not args.task:
        parser.print_help()
        sys.exit(1)
    
    task_name = args.task.lower()
    
    if task_name not in TASK_MAP:
        print(f"Error: Unknown task '{task_name}'")
        print(f"Available tasks: {', '.join(TASK_MAP.keys())}")
        sys.exit(1)
    
    task_class = TASK_MAP[task_name]
    task = task_class()
    
    try:
        task.execute_sequence()
        print(f"\n✓ {task_name} task completed successfully")
    except Exception as e:
        print(f"\n✗ {task_name} task failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
