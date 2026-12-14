import hashlib
import tempfile
import unittest
from pathlib import Path
from hyphie_vault import inventory


class InventoryTests(unittest.TestCase):
    def test_duplicates_and_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'a.pdf').write_bytes(b'same')
            (root / 'nested').mkdir()
            (root / 'nested' / 'b.png').write_bytes(b'same')
            (root / 'c.pdf').write_bytes(b'different')
            report = inventory(root)
            self.assertEqual(report['file_count'], 3)
            self.assertEqual(report['total_bytes'], 17)
            self.assertEqual(len(report['duplicate_groups']), 1)
            group = report['duplicate_groups'][0]
            self.assertEqual(group['paths'], ['a.pdf', 'nested/b.png'])
            self.assertEqual(group['sha256'], hashlib.sha256(b'same').hexdigest())
            self.assertEqual((root / 'a.pdf').read_bytes(), b'same')
            self.assertEqual(report['errors'], [])

    def test_hidden_and_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / '.hidden').write_text('private')
            (root / '.cache').mkdir()
            (root / '.cache' / 'data').write_text('private')
            self.assertEqual(inventory(root)['file_count'], 0)

    def test_symlink_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'a').write_text('hello')
            try:
                (root / 'link').symlink_to(root / 'a')
            except OSError:
                self.skipTest('Symlink creation unavailable')
            self.assertEqual(inventory(root)['file_count'], 1)

    def test_invalid_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'file').touch()
            with self.assertRaises(ValueError):
                inventory(root / 'file')
            with self.assertRaises(FileNotFoundError):
                inventory(root / 'missing')


if __name__ == '__main__':
    unittest.main()
