"""Exercise worker entry points without neural/network dependencies installed."""
import subprocess
import sys
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BLOCK_NEURAL = '''
import importlib.abc, sys
class BlockNeural(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split('.')[0] in {'requests', 'torch', 'diffusers', 'transformers'}:
            raise ModuleNotFoundError('Forbidden worker dependency: ' + fullname, name=fullname)
sys.meta_path.insert(0, BlockNeural())
'''

class LightweightWorkerTests(unittest.TestCase):
    def run_isolated(self, code):
        result = subprocess.run([sys.executable, '-c', BLOCK_NEURAL + textwrap.dedent(code)],
                                cwd=ROOT, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_shared_entry_points_import_without_neural_dependencies(self):
        self.run_isolated('''
            import relaxation.preview
            import relaxation.production
        ''')

    def test_recorded_rain_dispatch_avoids_model_dependencies(self):
        self.run_isolated('''
            import json, tempfile, types
            from pathlib import Path
            from unittest.mock import Mock
            from relaxation.preview import nature
            prepare = Mock(return_value='recorded')
            module = types.ModuleType('relaxation.field_rain')
            module.prepare = prepare
            sys.modules['relaxation.field_rain'] = module
            with tempfile.TemporaryDirectory() as directory:
                out = Path(directory)
                (out / 'plan.json').write_text(json.dumps({'nature_backend': 'field_recording', 'run_id': 'test'}))
                assert nature(out) == 'recorded'
                prepare.assert_called_once_with(out, 'test')
        ''')

    def test_model_stage_reports_missing_dependency_before_operation(self):
        self.run_isolated('''
            from unittest.mock import Mock
            from relaxation.model_download import load_model
            operation = Mock()
            try:
                load_model(operation)
            except RuntimeError as error:
                assert 'install requirements-relaxation.txt' in str(error)
                assert error.__cause__.name == 'requests'
            else:
                raise AssertionError('Missing model dependency was ignored')
            operation.assert_not_called()
        ''')
