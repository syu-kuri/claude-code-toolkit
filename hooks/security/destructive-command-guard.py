#!/usr/bin/env python3
"""Conservative lexical guard; never executes the inspected command."""
import json
import re
import sys


def main():
    try:
        data = json.load(sys.stdin)
        command = data['tool_input']['command']
        if not isinstance(command, str) or not command.strip():
            raise ValueError('missing command')
        # Deliberately conservative: also catches mentions in quoted strings.
        # Normalize ordinary shell quoting and escaped characters.
        normalized = re.sub(r"[\\\"']", '', command)
        if re.search(r'(?<![\w.-])rm(?![\w.-])', normalized):
            print('Blocked: rm is disabled in Claude Bash. Request manual deletion.', file=sys.stderr)
            return 2
        return 0
    except Exception:
        print('Blocked: unable to inspect Bash command.', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
