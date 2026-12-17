#!/usr/bin/env python3
"""Render the curated experience and projects in README from missions.json.
No network calls. Use --check in CI to validate without modifying files.
"""
import argparse
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / 'README.md'
CONFIG = ROOT / 'missions.json'


def render_table(entries, heading):
    rows = ['<table>', '  <tr>', '    <th align="left">ID</th>',
            f'    <th align="left">{heading}</th>', '    <th align="left">LOG</th>',
            '    <th align="right">STATUS</th>', '  </tr>']
    for entry in entries:
        title = f'<b>{escape(entry["name"])}</b>'
        if entry.get('url'):
            title = f'<a href="{escape(entry["url"], quote=True)}">{title}</a>'
        title += f'<br><sub>{escape(entry["role"])}</sub>'
        log = escape(entry['log'])
        if entry.get('demo'):
            log += f'<br><a href="{escape(entry["demo"], quote=True)}">Live demo</a>'
        rows.extend(['  <tr>', f'    <td><code>{escape(entry["id"])}</code></td>',
                     f'    <td>{title}</td>', f'    <td>{log}</td>',
                     f'    <td align="right"><code>{escape(entry["status"])}</code></td>', '  </tr>'])
    return '\n'.join(rows + ['</table>'])


def replace_section(text, section, body):
    start, end = f'<!-- {section}:START -->', f'<!-- {section}:END -->'
    if text.count(start) != 1 or text.count(end) != 1 or text.index(start) >= text.index(end):
        raise ValueError(f'Expected one ordered marker pair for {section}')
    a = text.index(start) + len(start)
    b = text.index(end)
    return f'{text[:a]}\n{body}\n{text[b:]}'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    cfg = json.loads(CONFIG.read_text(encoding='utf-8'))
    entries = cfg['experience'] + cfg['projects']
    for field in ('id', 'name'):
        values = [e[field].casefold() for e in entries]
        if len(values) != len(set(values)):
            raise ValueError(f'Duplicate {field} in missions.json')
    original = README.read_text(encoding='utf-8')
    updated = replace_section(original, 'EXPERIENCE', render_table(cfg['experience'], 'EXPERIENCE'))
    updated = replace_section(updated, 'PROJECTS', render_table(cfg['projects'], 'PROJECT'))
    if args.check:
        if updated != original:
            raise SystemExit('README out of sync. Run python scripts/update_missions.py and commit the result.')
        print('README matches curated mission data.')
    elif updated != original:
        README.write_text(updated, encoding='utf-8')
        print('README.md updated.')
    else:
        print('No changes.')


if __name__ == '__main__':
    main()
