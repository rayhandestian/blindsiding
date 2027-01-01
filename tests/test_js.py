"""The browser engine (docs/game.js) is a third implementation of the rules.
Compare it with the reference solver on the cases a browser is asked to play."""
import json
import shutil
import subprocess
import sys

import pytest

sys.path.insert(0, 'reference')
from ref import sorter_wins

pytestmark = pytest.mark.skipif(shutil.which('node') is None, reason='node not installed')


def test_js_engine_matches_reference():
    cases = [[1, 0, 2], [1, 0, 3], [1, 1, 3], [2, 0, 4], [2, 0, 5], [2, 1, 5], [2, 1, 6], [2, 2, 6], [2, 2, 7],
             [2, 3, 6], [3, 0, 5], [3, 0, 6], [3, 1, 6]]
    out = subprocess.run(['node', 'tools/js_table.js', json.dumps(cases)], capture_output=True, text=True).stdout
    got = json.loads(out)
    for k, L, n, w in got:
        assert w == sorter_wins(n, k, L), (k, L, n)
