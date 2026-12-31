"""Read-only access to one level of a zarr v2 scan, over HTTP or from a local folder."""
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

OPEN_DATA = "https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/"
PATIENCE = 120  # seconds to keep asking for a chunk before giving up


class Volume:
    """`source` is a URL, a local path, or a path below the open data bucket such as
    PHerc0332/volumes/20251211183505-2.399um-0.2m-78keV-masked.zarr."""

    def __init__(self, source, level=0, threads=24):
        source = source.rstrip("/")
        if source.startswith("s3://"):
            source = "https://{}.s3.amazonaws.com/{}".format(*source[5:].split("/", 1))
        if not source.startswith("http") and not os.path.isdir(source):
            print(f"{source} is not a folder on this computer; looking for it in the open data bucket", flush=True)
            source = OPEN_DATA + source
        self.root, self.level = f"{source}/{level}/", level
        self.remote = source.startswith("http")
        self.pool = ThreadPoolExecutor(threads)
        if self.remote:
            import requests

            self.session = requests.Session()
            self.session.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=64, max_retries=3))
        meta = self._bytes(".zarray")
        if meta is None:
            raise FileNotFoundError(
                f"no zarr v2 array at {self.root} (it has no .zarray): check the path and the level; zarr v3 cannot be read"
            )
        meta = json.loads(meta)
        self.shape, self.chunks = tuple(meta["shape"]), tuple(meta["chunks"])
        self.dtype, self.separator = np.dtype(meta["dtype"]), meta.get("dimension_separator", ".")
        self.codec = None
        if meta.get("compressor"):
            import numcodecs

            self.codec = numcodecs.get_codec(meta["compressor"])

    def _bytes(self, key):
        """The stored bytes, or None where the scan holds nothing (masked regions have no chunk)."""
        if not self.remote:
            path = os.path.join(self.root, key)
            return open(path, "rb").read() if os.path.exists(path) else None
        give_up, wait = time.monotonic() + PATIENCE, 1
        while True:
            try:
                r = self.session.get(self.root + key, timeout=(20, 90))
                if r.status_code in (403, 404):
                    return None
                r.raise_for_status()
                return r.content
            except Exception:
                if time.monotonic() > give_up:
                    raise
                time.sleep(wait)
                wait = min(2 * wait, 20)

    def read(self, lo, hi):
        """The box lo <= (z, y, x) < hi; zero outside the scan and where there is no chunk."""
        lo, hi = [int(v) for v in lo], [int(v) for v in hi]
        out = np.zeros([b - a for a, b in zip(lo, hi)], self.dtype)
        spans = [range(max(a, 0) // c, (min(b, s) - 1) // c + 1) for a, b, c, s in zip(lo, hi, self.chunks, self.shape)]

        def copy(index):
            raw = self._bytes(self.separator.join(map(str, index)))
            if raw is None:
                return
            size = int(np.prod(self.chunks)) * self.dtype.itemsize
            if self.codec is not None and len(raw) != size:
                raw = self.codec.decode(raw)
            chunk = np.frombuffer(raw, self.dtype).reshape(self.chunks)
            o = [i * c for i, c in zip(index, self.chunks)]
            a = [max(l, p) for l, p in zip(lo, o)]
            b = [min(h, p + c, s) for h, p, c, s in zip(hi, o, self.chunks, self.shape)]
            if all(q > p for p, q in zip(a, b)):
                out[tuple(slice(p - l, q - l) for p, q, l in zip(a, b, lo))] = chunk[
                    tuple(slice(p - q0, q - q0) for p, q, q0 in zip(a, b, o))
                ]

        list(self.pool.map(copy, [(i, j, k) for i in spans[0] for j in spans[1] for k in spans[2]]))
        return out
