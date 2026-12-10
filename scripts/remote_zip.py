"""Read single members of a large remote zip (e.g. a Zenodo record) with HTTP range requests, without downloading
the whole archive. The server must support Range (Zenodo does).
Usage:
  python scripts/remote_zip.py list URL [PATTERN]
  python scripts/remote_zip.py get URL OUT_DIR PATTERN [PATTERN ...]   (fnmatch patterns on member names)"""
import fnmatch, io, os, sys, urllib.request, zipfile


class HttpRangeFile(io.RawIOBase):
    def __init__(self, url):
        self.url, self.pos = url, 0
        req = urllib.request.Request(url, method='HEAD')
        with urllib.request.urlopen(req) as r:
            self.size = int(r.headers['Content-Length'])

    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos

    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.size + off
        return self.pos

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        if n == 0 or self.pos >= self.size:
            return b''
        end = min(self.pos + n, self.size) - 1
        req = urllib.request.Request(self.url, headers={'Range': f'bytes={self.pos}-{end}'})
        with urllib.request.urlopen(req) as r:
            data = r.read()
        self.pos += len(data)
        return data

    def readinto(self, b):
        d = self.read(len(b)); b[:len(d)] = d; return len(d)


def open_zip(url):
    return zipfile.ZipFile(io.BufferedReader(HttpRangeFile(url), buffer_size=1 << 20))


def main():
    cmd, url = sys.argv[1], sys.argv[2]
    z = open_zip(url)
    if cmd == 'list':
        pat = sys.argv[3] if len(sys.argv) > 3 else '*'
        for i in z.infolist():
            if fnmatch.fnmatch(i.filename, pat):
                print(i.filename, i.file_size)
        return
    out, pats = sys.argv[3], sys.argv[4:]
    for i in z.infolist():
        if i.is_dir() or not any(fnmatch.fnmatch(i.filename, p) for p in pats):
            continue
        dst = os.path.join(out, i.filename)
        if os.path.exists(dst) and os.path.getsize(dst) == i.file_size:
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with z.open(i) as src, open(dst + '.part', 'wb') as fh:
            while True:
                b = src.read(8 << 20)
                if not b:
                    break
                fh.write(b)
        os.replace(dst + '.part', dst)
        print('got', i.filename, i.file_size, flush=True)


if __name__ == '__main__':
    main()
