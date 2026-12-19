import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from agent.workflow import main


class DefaultTests(unittest.TestCase):
    def preview(self, stage):
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(main(['defaults', stage]), 0)
        return json.loads(output.getvalue())

    def test_defaults(self):
        self.assertEqual(self.preview('development')['total_seconds'], 1200)
        result = self.preview('optimization')
        self.assertEqual(result['total_seconds'], 1800)
        self.assertEqual(result['defaults']['initial_candidates'], 10)
        self.assertEqual(result['acceptance'], dict(min_speedup=1.05, max_regression=0.03))

    def test_invalid_budget(self):
        with patch('agent.workflow.Path.read_text', return_value='{"budget_minutes":0}'):
            self.assertEqual(main(['defaults', 'development']), 2)
