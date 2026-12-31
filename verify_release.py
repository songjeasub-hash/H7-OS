"""Check an H7 OS Only ZIP or IMG without extracting it or writing to an SD card."""
import hashlib
import sys
from pathlib import Path

EXPECTED = {
    '.zip': (572694355, 'd7b85343fb72c061b0e7a6f4e055d9305a35ca76e6d44b89e0c75c1abc768e28'),
    '.img': (42949672960, '0f7e70debff7f5da4980c9bd64ef48779131842057edc4d5269b0c2f56ff6dfd')
}

def check(path):
    if not path.is_file() or path.suffix.lower() not in EXPECTED:
        return False
    size, expected = EXPECTED[path.suffix.lower()]
    if path.stat().st_size != size:
        return False
    digest = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest() == expected

if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('python verify_release.py H7-1.2.15-OS-ONLY-ARTFLIX.zip')
    try:
        valid = check(Path(sys.argv[1]))
    except OSError:
        valid = False
    if not valid:
        raise SystemExit('FAIL | Unexpected file, size or SHA-256')
    print('PASS | H7 OS 1.2.15 OS ONLY ARTFLIX | SHA-256')
