"""Local, read-only digital asset inventory. Python 3.10+."""
import argparse
import hashlib
import json
import os
from pathlib import Path


def inventory(root: Path) -> dict:
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError('Choose a directory, not a file.')
    files, errors, groups = [], [], {}

    def walk_error(exc):
        errors.append({'path': os.path.relpath(exc.filename, root), 'error': str(exc.strerror)})

    for directory, dirs, names in os.walk(root, followlinks=False, onerror=walk_error):
        dirs[:] = sorted(d for d in dirs if not (Path(directory) / d).is_symlink() and not d.startswith('.'))
        for name in sorted(names):
            path = Path(directory) / name
            if name.startswith('.') or path.is_symlink():
                continue
            relative = path.relative_to(root).as_posix()
            try:
                if not path.is_file():
                    continue
                before = path.stat()
                digest = hashlib.sha256()
                with path.open('rb') as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                        digest.update(chunk)
                after = path.stat()
                if (before.st_size, before.st_mtime_ns, before.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino):
                    errors.append({'path': relative, 'error': 'File changed during scan'})
                    continue
                checksum = digest.hexdigest()
                files.append({'path': relative, 'bytes': after.st_size, 'extension': path.suffix.lower(), 'sha256': checksum})
                groups.setdefault((after.st_size, checksum), []).append(relative)
            except OSError as exc:
                errors.append({'path': relative, 'error': str(exc.strerror or type(exc).__name__)})
    duplicates = [{'bytes_each': size, 'sha256': digest, 'paths': paths} for (size, digest), paths in groups.items() if len(paths) > 1]
    return {'file_count': len(files), 'total_bytes': sum(f['bytes'] for f in files), 'files': files, 'duplicate_groups': duplicates, 'errors': errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='Folder to inventory')
    args = parser.parse_args()
    try:
        report = inventory(args.directory)
    except (OSError, ValueError) as exc:
        parser.exit(2, f'Error: {exc}\n')
    print(json.dumps(report, indent=2, ensure_ascii=True))
    return 1 if report['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
