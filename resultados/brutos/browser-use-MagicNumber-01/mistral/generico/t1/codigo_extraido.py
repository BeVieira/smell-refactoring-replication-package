from re import search, compile as re_compile
from typing import Any, Optional
import json
from pathlib import Path
import logging

LINK, FILE = map(re_compile, ['<http[^>]+>', '<file:[^>]+>'])

def check_delivery(ctx: RunContext[Session], value: Any) -> None:
    s = ctx.deps
    text = as_text(value)

    if s.checked_delivery:
        return

    problem: Optional[(str, str)] = None

    if not search(r'[^\W_]', text) or (not isinstance(value, str) and not json.loads(text)):
        problem = ('The result {} is a placeholder, not the answer.'.format(text[:20]), 'delivery_placeholder')
    elif missing_files(text):
        problem = ('These linked files do not exist in the workspace: {}.\n{}'.format(', '.join(missing_files(text)[:10]), missing_files(text)[10:]), 'delivery_missing_files')

    if problem:
        what, cause = problem
        if ctx.run_step > s.max_steps:
            logging.warning(printable(f'Delivered as it is on the last request: {redact(what, s.repl.secrets)}'))
        else:
            s.checked_delivery = True
            s.rec.retry(cause)
            raise ModelRetry(f'{what} Deliver the actual result: finish_from_repl with the existing records, or finish with the full answer inline. Do not repeat browser actions.')

def missing_files(text: str) -> tuple[list[str], str]:
    links = list(set(LINK.findall(text) + FILE.findall(text)))
    missing = [link for link in links if not link.startswith(('http://', 'https://', '#', '//')) and not (s.repl.workspace / link.split('#')[0]).exists() for s in (s.repl.workspace, s.repl.workspace / 'downloads')]
    return missing, '\n'.join(missing)
