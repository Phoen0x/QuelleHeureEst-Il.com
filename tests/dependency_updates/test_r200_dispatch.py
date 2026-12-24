"""FR : vérifier la barrière d'intégrité sans exécuter le contrôleur.
EN: verify the integrity gate without executing the controller.
"""
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]
GUARD = 'Scripts/check-rustix-rustsec.py'
GLOBALS = runpy.run_path(str(ROOT / 'Scripts/check-sqlite-rustsec.py'))['dispatch_rustix'].__globals__
dispatch = GLOBALS['dispatch_rustix']


class DispatchIntegrityTests(unittest.TestCase):
    def assert_rejected_before_compilation(self, root, diagnostic):
        with patch.dict(GLOBALS, {'ROOT': root}):
            with patch.dict(GLOBALS, {'compile': Mock(), 'exec': Mock()}):
                with self.assertRaisesRegex(AssertionError, diagnostic):
                    dispatch()
                GLOBALS['compile'].assert_not_called()
                GLOBALS['exec'].assert_not_called()

    def test_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            guard = root / GUARD
            guard.parent.mkdir()
            guard.write_bytes(b'\x00\xff non-source fixture\n')
            self.assert_rejected_before_compilation(root, 'Rustix guard bytes changed')

    def test_missing_source(self):
        with tempfile.TemporaryDirectory() as temp:
            self.assert_rejected_before_compilation(Path(temp), 'Missing/replaced')

    def test_symlink_to_authentic_source(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            guard = root / GUARD
            guard.parent.mkdir()
            guard.symlink_to(ROOT / GUARD)
            self.assert_rejected_before_compilation(root, 'Missing/replaced')

    def test_only_verified_bytes_reach_compilation(self):
        source = (ROOT / GUARD).read_bytes()
        with patch.dict(GLOBALS, {
            'read': Mock(return_value=source),
            'compile': Mock(),
            'exec': Mock(),
        }):
            dispatch()
            GLOBALS['read'].assert_called_once_with(GUARD)
            filename = str(ROOT / GUARD)
            args = GLOBALS['compile'].call_args.args
            self.assertEqual(args, (source, filename, 'exec'))
            self.assertIs(args[0], source)
            compiled, namespace = GLOBALS['exec'].call_args.args
            self.assertIs(compiled, GLOBALS['compile'].return_value)
            self.assertEqual(namespace['__file__'], filename)
            self.assertEqual(namespace['__name__'], '__main__')


if __name__ == '__main__':
    unittest.main()
