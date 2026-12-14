#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Download verified West Lake Snow v1.0.0 assets. Python 3.9+ standard library."""
import argparse
import concurrent.futures
import hashlib
import http.client
import os
from pathlib import Path
import re
import shutil
import sys
import time
import urllib.request

BASE = 'https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/'
# Byte counts and SHA-256 are pinned so a standalone copy can verify an offline join.
FILES = {'Huxin_1080p.mp4': (230826390, '7c0a040b56cca0d4067b3ad0579622ab5a5c027419e03eb41ecbd159dbc6b948'),
 'Huxin_4K.mp4': (1027605565, '89915df23a481483a2dcf25baefe4ad6d0923cf9df57b3587ff554f59fca39c0'),
 'Huxin_Guest_Revised.mp4': (11888318, 'aee72dfd0e5a23fba658e1003a12f6ba8f6c353920ca34e5cfa28a3263f24be9'),
 'Huxin_ImageMaster_444_10bit.mp4': (1798479000, '032a4d1be354e9d61ff444c2e145ca8e257bc517711b82a6dcc438af692d2399'),
 'Huxin_Render.zip': (414803496, '8c69e53bbc201495f98f468b51efbdeb3c3ccab144e5311aa31e7c0290a28881'),
 'Huxin_Studio.zip.001': (1992294400, '2ad47aaceded8a947baab04db45665b95a21971666e85da565c52dab8f8cdf38'),
 'Huxin_Studio.zip.002': (1992294400, 'f0da0af1fbad30286c8a60c374dfe0a467e37cab0de0fe866ee0de744a56e352'),
 'Huxin_Studio.zip.003': (1992294400, '5a90e31caca6c7aba24e7bccec551ab23d62690daa73bcec98ee79cc68236d11'),
 'Huxin_Studio.zip.004': (1862567825, 'c0f717770e756f1011d94488cfba6802669bdebef4a7a3c06492f677559a9c9c'),
 'WestLake_1080p.mp4': (56427675, 'e4d574dc3753533b9effd460f68e2260aa9c9f758f7f60b156d6f20d8da33d90'),
 'WestLake_4K.mp4': (339586585, 'd0ec6bf23bc8e7dd08e023af520c47b18b3c2412ef433434df2b46d69e87884a'),
 'WestLake_Project.zip': (169327476, 'c177de52e9de54defc5d417cf50d526536eed172674f94248c4593f84b69496c'),
 'Huxin_Studio.zip': (7839451025, 'd32a936b6f31f99794bd3b79b65c98701f1e4d4d00e3a3459f73f774577789d8')}
FULL = 'Huxin_Studio.zip'
VOLUMES = [FULL + '.%03d' % n for n in range(1, 5)]
SETS = {
    'watch': ['Huxin_1080p.mp4'],
    'preview': ['Huxin_Guest_Revised.mp4'],
    '4k': ['Huxin_4K.mp4'],
    'master': ['Huxin_ImageMaster_444_10bit.mp4'],
    'render': ['Huxin_Render.zip'],
    'studio': VOLUMES,
    'westlake': ['WestLake_Project.zip'],
    'films': ['Huxin_4K.mp4', 'WestLake_4K.mp4'],
    'all': [k for k in FILES if k != FULL],
}
CHUNK = 4 * 1024 * 1024


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as src:
        for b in iter(lambda: src.read(CHUNK), b''):
            h.update(b)
    return h.hexdigest()


def verify(path, name=None):
    want_size, want_digest = FILES[name or path.name]
    if not path.is_file() or path.stat().st_size != want_size:
        raise ValueError('Missing or incomplete file: ' + str(path))
    if digest(path) != want_digest:
        raise ValueError('SHA-256 mismatch: ' + str(path))
    return path


def get(root, name, offline=False):
    target = root / name
    if target.exists() or offline:
        verify(target)
        print('Verified', name, flush=True)
        return target
    part = target.with_name(target.name + '.part')
    if part.is_symlink() or target.is_symlink():
        raise ValueError('Choose a directory without symbolic links for ' + name)
    size = FILES[name][0]
    for attempt in range(5):
        done = part.stat().st_size if part.exists() else 0
        if done > size:
            raise ValueError('Unexpected partial file: ' + str(part))
        if done == size:
            break
        headers = {'User-Agent': 'westlake-snow/1.0', 'Accept-Encoding': 'identity'}
        if done:
            headers['Range'] = 'bytes=%d-' % done
        req = urllib.request.Request(BASE + name, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=120) as response:
                if response.status == 206:
                    span = re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)', response.headers.get('Content-Range', ''))
                    if (not span or int(span[1]) != done or int(span[3]) != size
                            or int(span[2]) + 1 != size):
                        raise ValueError('Invalid byte range for ' + name)
                elif response.status == 200:
                    done = 0  # This server returned the full file.
                else:
                    raise OSError('Unexpected HTTP status %s' % response.status)
                with part.open('ab' if done else 'wb') as fd:
                    print('Downloading', name, 'from byte', done, flush=True)
                    last = time.monotonic()
                    while True:
                        buf = response.read(CHUNK)
                        if not buf:
                            break
                        if fd.tell() + len(buf) > size:
                            raise ValueError('Too many bytes for ' + name)
                        fd.write(buf)
                        if time.monotonic() - last >= 12:
                            print(name, '%d%%' % (100 * fd.tell() / size), flush=True)
                            last = time.monotonic()
                    if fd.tell() != size:
                        raise OSError('Short response for ' + name)
            break
        except (OSError, http.client.HTTPException) as error:
            if attempt == 4:
                raise
            print('Retrying', name, type(error).__name__, flush=True)
            time.sleep(2 ** attempt)
    verify(part, name)
    if target.exists():
        raise FileExistsError(target)
    part.replace(target)
    print('Verified', name, flush=True)
    return target


def join(root):
    """Concatenate byte ranges. An existing final archive is never overwritten."""
    destination = root / FULL
    if destination.is_symlink():
        raise ValueError('Use a regular file for ' + str(destination))
    if destination.exists():
        return verify(destination)
    if shutil.disk_usage(root).free < FILES[FULL][0]:
        raise OSError('More disk space is needed to assemble ' + FULL)
    temp = root / (FULL + '.joining')
    # Exclusive open protects an earlier run or another process.
    with temp.open('xb') as out:
        try:
            total = hashlib.sha256()
            for name in VOLUMES:
                expected, signed = FILES[name]
                current = hashlib.sha256()
                path = root / name
                if not path.is_file() or path.stat().st_size != expected:
                    raise ValueError('Missing or incomplete volume: ' + name)
                with path.open('rb') as src:
                    for buf in iter(lambda: src.read(CHUNK), b''):
                        current.update(buf)
                        total.update(buf)
                        out.write(buf)
                if current.hexdigest() != signed:
                    raise ValueError('SHA-256 mismatch: ' + name)
            if (out.tell(), total.hexdigest()) != FILES[FULL]:
                raise ValueError('Assembled archive does not match ' + FULL)
            out.flush()
            os.fsync(out.fileno())
        except BaseException:
            out.close()
            temp.unlink(missing_ok=True)
            raise
    if destination.exists():
        raise FileExistsError(destination)
    temp.replace(destination)
    print('Joined and verified', destination, flush=True)
    return destination


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('group', choices=SETS, help='Choose a download set. The studio set joins four parts automatically.')
    cli.add_argument('--dir', type=Path, default=Path('downloads'), help='Download directory (default: downloads)')
    cli.add_argument('--offline', action='store_true', help='Use local files only. Also joins four verified studio parts.')
    cli.add_argument('--jobs', type=int, default=2, choices=[1, 2, 3, 4], help='Parallel transfers')
    args = cli.parse_args(argv)
    root = args.dir.resolve()
    root.mkdir(exist_ok=True, parents=True)
    names = list(SETS[args.group])
    if args.group == 'studio' and (root / FULL).is_file():
        verify(root / FULL)
        print('Verified', root / FULL)
        return
    if args.offline and args.group == 'studio':
        join(root)
        return
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = [pool.submit(get, root, name, args.offline) for name in names]
        for result in results:
            result.result()
    if args.group in ('studio', 'all'):
        join(root)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, http.client.HTTPException) as problem:
        sys.exit(str(problem))

