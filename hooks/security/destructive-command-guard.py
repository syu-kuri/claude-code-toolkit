#!/usr/bin/env python3
"""Inspect direct rm invocations without executing them."""
import json
import os
from pathlib import Path
import re
import shlex
import sys


def inspect(command, cwd, home):
    normalized = re.sub(r"[\\\"']", '', command)
    if not re.search(r'(?<![\w.-])rm(?![\w.-])', normalized):
        return
    # Only allow simple, statically inspectable invocations.
    if re.search(r'[;&|<>\x60$*?\[\]{}\\\n\r]', command):
        raise ValueError('rm with shell expansion or compound syntax')
    tokens = shlex.split(command)
    if tokens and tokens[0] == 'sudo':
        tokens.pop(0)
    if not tokens or tokens.pop(0) not in ('rm', '/bin/rm', '/usr/bin/rm'):
        raise ValueError('indirect rm invocation')
    cwd = Path(cwd)
    home = Path(home).resolve()
    if not cwd.is_absolute() or not cwd.is_dir():
        raise ValueError('unknown working directory')
    targets = []
    options = True
    for token in tokens:
        if options and token == '--':
            options = False
        elif options and token.startswith('-'):
            if not (re.fullmatch(r'-[rRfiIvFd]+', token) or token in (
                '--recursive', '--force', '--interactive', '--verbose',
                '--one-file-system', '--preserve-root')):
                raise ValueError('unsupported rm option')
        else:
            targets.append(token)
    if not targets:
        return  # rm itself reports missing operands
    for target in targets:
        if target.startswith('~') and target != '~' and not target.startswith('~/'):
            raise ValueError('unknown home expansion')
        path = home / target[2:] if target.startswith('~/') else (
            home if target == '~' else cwd / target)
        # Check both lexical and symlink-resolved paths.
        for candidate in (Path(os.path.abspath(path)), path.resolve()):
            try:
                relative = candidate.relative_to(home)
            except ValueError:
                raise ValueError('target outside user home: ' + str(candidate))
            if len(relative.parts) < 2:
                raise ValueError('protected home or direct child: ' + str(candidate))
            if relative.parts[0] in ('.ssh', '.gnupg', '.claude', '.config',
                                     '.aws', '.kube', '.local', 'Library'):
                raise ValueError('protected configuration: ' + str(candidate))


def main():
    try:
        data = json.load(sys.stdin)
        command = data['tool_input']['command']
        if not isinstance(command, str) or not command.strip():
            raise ValueError('missing command')
        inspect(command, data['cwd'], Path.home())
        return 0
    except Exception as exc:
        print('Blocked: ' + str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
