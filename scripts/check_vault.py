#!/usr/bin/env python3
"""Check project-memory structure and references (stdlib, Python 3.11+).

Symbol checks are advisory: existence does not verify the surrounding claim.
--stale compares cited tracked files at each note's revision with HEAD; it
cannot detect uncommitted edits or an uncited dependency. --changed [BASE]
also couples changed non-vault sources to their citing notes. Without BASE,
check staged, unstaged and untracked paths; with BASE, check BASE...HEAD.
Missing note reviews are warnings, or errors with --strict. --trailers-from
reads explicit 'Vault-Reviewed: Note, Other Note' acknowledgements from a
commit message or PR body. A changed note or acknowledgement records review,
not proof of claim accuracy. Normal structural checks always run.
"""
from __future__ import annotations

import argparse
import ast
import datetime as dt
import json
from pathlib import Path
import re
import subprocess
import sys
import tomllib

REQUIRED = {'type', 'summary', 'source', 'status', 'reviewed', 'revision'}
LINK = re.compile(r'\[\[([^\]]+)\]\]')


def scalar(value: str) -> str:
    value = value.strip()
    if value.startswith('"'):
        try:
            return json.loads(value)
        except ValueError:
            pass
    return value.strip("'\"")


def frontmatter(text: str) -> dict[str, str | list[str]]:
    if not text.startswith('---\n'):
        return {}
    block, separator, _ = text[4:].partition('\n---')
    if not separator:
        return {}
    fields: dict[str, str | list[str]] = {}
    key = ''
    for line in block.splitlines():
        match = re.match(r'^([\w-]+):\s*(.*)$', line)
        if match:
            key, value = match.groups()
            fields[key] = scalar(value) if value else []
        elif line.strip().startswith('- ') and isinstance(fields.get(key), list):
            fields[key].append(scalar(line.strip()[2:]))
    return fields


def normalized(value: str) -> str:
    return re.sub(r'[^\w]+', ' ', value.lower()).strip()


def symbol_exists(path: Path, symbol: str) -> bool:
    text = path.read_text(encoding='utf-8')
    if path.suffix == '.py':
        tree = ast.parse(text)
        names = {node.name for node in ast.walk(tree)
                 if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                targets = node.targets
            elif isinstance(node, (ast.AnnAssign, ast.NamedExpr)):
                targets = [node.target]
            else:
                continue
            names.update(child.id for target in targets for child in ast.walk(target)
                         if isinstance(child, ast.Name))
        return symbol.rsplit('.', 1)[-1] in names
    if path.suffix == '.md':
        headings = {normalized(line.lstrip('#').strip()) for line in text.splitlines()
                    if line.startswith('#')}
        # A heading itself may contain commas, as may a list of headings.
        def matches(value: str) -> bool:
            value = normalized(value)
            if value in headings:
                return True
            return any(value.startswith(heading + ' ') and matches(value[len(heading):])
                       for heading in headings)
        return matches(symbol)
    if path.suffix == '.json' and symbol.startswith('/'):
        value = json.loads(text)
        try:
            for part in symbol[1:].split('/'):
                part = part.replace('~1', '/').replace('~0', '~')
                value = value[int(part)] if isinstance(value, list) else value[part]
        except (KeyError, ValueError, IndexError, TypeError):
            return False
        return True
    if path.suffix == '.toml':
        value = tomllib.loads(text)
        try:
            for part in symbol.split('.'):
                value = value[part]
            return True
        except (KeyError, TypeError):
            return symbol in text
    return symbol in text


def git_paths(root: Path, *args: str) -> set[str]:
    result = subprocess.run(['git', *args], cwd=root, capture_output=True, check=True)
    return {path.decode('utf-8') for path in result.stdout.split(b'\0') if path}


def changed_paths(root: Path, base: str | None = None) -> set[str]:
    if base is not None:
        return git_paths(root, 'diff', '--name-only', '-z', '--no-renames', f'{base}...HEAD', '--')
    # Include each layer: an unstaged reversal must not hide a staged change.
    return (git_paths(root, 'diff', '--name-only', '-z', '--no-renames', 'HEAD', '--')
            | git_paths(root, 'diff', '--cached', '--name-only', '-z', '--no-renames', '--')
            | git_paths(root, 'diff', '--name-only', '-z', '--no-renames', '--')
            | git_paths(root, 'ls-files', '--others', '--exclude-standard', '-z'))


def source_notes(root: Path) -> dict[str, set[str]]:
    """Map cited non-vault paths to repository-relative note paths."""
    result: dict[str, set[str]] = {}
    for path in sorted((root / 'vault').rglob('*.md')):
        sources = frontmatter(path.read_text(encoding='utf-8')).get('source', [])
        if isinstance(sources, list):
            for entry in sources:
                source, separator, _ = entry.partition(': ')
                if separator and not source.startswith('vault/'):
                    result.setdefault(source, set()).add(path.relative_to(root).as_posix())
    return result


def reviewed_notes(root: Path, text: str) -> tuple[set[str], list[str]]:
    notes = {path.relative_to(root).as_posix() for path in (root / 'vault').rglob('*.md')}
    reviewed: set[str] = set()
    errors: list[str] = []
    for value in re.findall(r'^Vault-Reviewed:[ \t]*([^\n]*)$', text, re.M | re.I):
        for raw in value.split(','):
            name = raw.strip().removesuffix('.md')
            candidates = {path for path in notes
                          if name in {Path(path).stem, path.removesuffix('.md'),
                                      path.removeprefix('vault/').removesuffix('.md')}}
            if len(candidates) != 1:
                errors.append(f'Vault-Reviewed: unknown or ambiguous note {raw.strip()!r}')
            else:
                reviewed.update(candidates)
    return reviewed, errors


def check_changes(root: Path, base: str | None = None, *, strict: bool = False,
                  trailers_from: Path | None = None) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    try:
        changed = changed_paths(root, base)
        reviewed, trailer_errors = reviewed_notes(
            root, trailers_from.read_text(encoding='utf-8') if trailers_from else '')
        errors.extend(trailer_errors)
        for source, notes in sorted(source_notes(root).items()):
            missing = sorted(notes - changed - reviewed)
            if source in changed and missing:
                message = f'{source}: changed source; review citing notes: {", ".join(missing)}'
                (errors if strict else warnings).append(message)
    except (subprocess.CalledProcessError, OSError, UnicodeError) as exc:
        errors.append(f'cannot check changed sources: {exc}')
    return errors, warnings


def check(root: Path, stale: bool = False) -> tuple[list[str], list[str]]:
    vault = root / 'vault'
    errors: list[str] = []
    warnings: list[str] = []
    paths = sorted(vault.rglob('*.md'))
    if not paths:
        return ['vault contains no Markdown notes'], []
    notes = {path.relative_to(vault).with_suffix('').as_posix(): path for path in paths}
    by_name: dict[str, list[str]] = {}
    for name in notes:
        by_name.setdefault(Path(name).name, []).append(name)
    graph: dict[str, set[str]] = {name: set() for name in notes}
    topics = set()
    diff_cache: dict[str, list[str] | None] = {}
    for name, path in notes.items():
        text = path.read_text(encoding='utf-8')
        fields = frontmatter(text)
        for raw in LINK.findall(text):
            target = raw.split('|', 1)[0].split('#', 1)[0].strip().removesuffix('.md')
            if not target:
                target = name
            candidates = [target] if target in notes else by_name.get(target, [])
            if len(candidates) != 1:
                errors.append(f'{name}: unresolved or ambiguous link [[{raw}]]')
            else:
                graph[name].add(candidates[0])
        if fields.get('type') == 'instructions':
            continue
        topics.add(name)
        for key in sorted(REQUIRED - fields.keys()):
            errors.append(f'{name}: missing frontmatter {key}')
        for key in REQUIRED - {'source'}:
            if key in fields and (not isinstance(fields[key], str) or not fields[key].strip()):
                errors.append(f'{name}: {key} must be a nonempty scalar')
        if fields.get('status') not in {'verified', 'proposed', 'inferred'}:
            errors.append(f'{name}: invalid status {fields.get("status")!r}')
        if fields.get('type') in {'module', 'model'} and not re.search(r'^## Gotchas\s*$', text, re.M):
            errors.append(f'{name}: missing ## Gotchas')
        try:
            dt.date.fromisoformat(str(fields.get('reviewed', '')))
        except ValueError:
            errors.append(f'{name}: reviewed must be an ISO date')
        sources = fields.get('source', [])
        if not isinstance(sources, list) or not sources:
            errors.append(f'{name}: source must be a nonempty list')
            sources = []
        cited = set()
        for entry in sources:
            file, separator, symbols = entry.partition(': ')
            source_path = root / file
            if not separator or not symbols:
                errors.append(f'{name}: expected source "file: symbol", got {entry!r}')
                continue
            if Path(file).is_absolute() or '..' in Path(file).parts:
                errors.append(f'{name}: source must be repository-relative: {file}')
                continue
            if not source_path.is_file():
                errors.append(f'{name}: missing source file {file}')
                continue
            cited.add(file)
            # Comma-separated source symbols are the vault's compact convention.
            try:
                whole_found = symbol_exists(source_path, symbols)
            except (OSError, UnicodeError, SyntaxError, ValueError):
                whole_found = False
            for symbol in ([] if whole_found else symbols.split(', ')):
                try:
                    found = symbol_exists(source_path, symbol)
                except (OSError, UnicodeError, SyntaxError, ValueError) as exc:
                    warnings.append(f'{name}: cannot inspect {file}: {exc}')
                    continue
                if not found:
                    warnings.append(f'{name}: source symbol not found: {file}: {symbol}')
        if stale:
            revision = str(fields.get('revision', ''))
            if revision not in diff_cache:
                result = subprocess.run(['git', 'diff', '--name-only', revision, 'HEAD', '--'],
                                        cwd=root, text=True, capture_output=True)
                diff_cache[revision] = result.stdout.splitlines() if result.returncode == 0 else None
            changed = diff_cache[revision]
            if changed is None:
                errors.append(f'{name}: cannot compare revision {revision!r} with HEAD')
            else:
                for file in sorted(cited.intersection(changed)):
                    errors.append(f'{name}: stale source changed since {revision}: {file}')
    reached = set()
    pending = ['Index'] if 'Index' in notes else []
    if not pending:
        errors.append('missing Index.md')
    while pending:
        name = pending.pop()
        if name not in reached:
            reached.add(name)
            pending.extend(graph[name] - reached)
    errors.extend(f'{name}: topic unreachable from Index' for name in sorted(topics - reached))
    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stale', action='store_true', help='also compare cited files with HEAD')
    parser.add_argument('--changed', nargs='?', const='', metavar='BASE',
                        help='couple source changes to note reviews; default: working tree, or BASE...HEAD')
    parser.add_argument('--strict', action='store_true', help='make missing change-coupled reviews errors')
    parser.add_argument('--trailers-from', type=Path, metavar='FILE',
                        help='read Vault-Reviewed: Note, Other Note from a commit message or PR body')
    args = parser.parse_args()
    if (args.strict or args.trailers_from) and args.changed is None:
        parser.error('--strict and --trailers-from require --changed')
    root = Path(__file__).resolve().parents[1]
    errors, warnings = check(root, args.stale)
    if args.changed is not None:
        change_errors, change_warnings = check_changes(
            root, args.changed or None, strict=args.strict, trailers_from=args.trailers_from)
        errors.extend(change_errors)
        warnings.extend(change_warnings)
    for warning in warnings:
        print(f'WARNING: {warning}')
    for error in errors:
        print(f'ERROR: {error}')
    print(f'Vault check: {len(errors)} error(s), {len(warnings)} warning(s)')
    return int(bool(errors))


if __name__ == '__main__':
    sys.exit(main())
