"""Search public LIGO data for gravitational-wave "echoes" after black-hole mergers.

If a black hole's horizon were replaced by a surface that bounces waves back
(as in black-to-white-hole and other "bounce" ideas), the ringdown after a merger
would be followed by fainter copies of itself, spaced by a predictable delay:

    dt_echo ~ (4 G M / c^3) * (1 + 1 / sqrt(1 - a^2)) * ln(M / M_planck)

M is the final mass as the detectors see it (source mass times 1 + z) and a is its
spin (the leading term of Eq. 2 in Abedi, Dykaar & Afshordi 2017, about 2% below
the exact value). Standard general relativity predicts no echoes.

Method, per event and detector:
  1. Read about 8 minutes of 4 kHz strain around the merger from GWOSC. Only the parts
     of each HDF5 file that are needed are downloaded, through HTTP range requests.
  2. Whiten the data with its own noise spectrum and keep 30-400 Hz.
  3. Cut the merger itself (40 ms before to 20 ms after the peak) as a template and
     correlate it with the data, giving a signal-to-noise-like series.
  4. Score: the sum, over the first five echo times, of the strongest correlation
     within 2 ms of each, for delays 85-115% of the prediction (mass and spin are
     uncertain). Add the two detectors' scores and keep the best delay.
  5. Repeat the exact same search with the "merger time" moved to hundreds of times
     where nothing happened. The p-value is the share of those that score as high or
     higher: about 0.5 means nothing unusual, under 0.01 would be worth a closer look.

This is a simple, transparent search, not the full analysis LIGO teams run. A low
p-value would be a reason to look harder, not a discovery.
"""
import csv
import math
import os
import time

import requests

GWOSC = "https://gwosc.org/eventapi/json/GWTC/"
EVENTS = ["GW250114_082203", "GW240920_124024", "GW231226_101520", "GW241127_061008",
          "GW240621_195059", "GW200129_065458", "GW150914"]
DETECTORS = ("H1", "L1")
HALF_WINDOW = 240        # seconds of data on each side of the merger
N_ECHOES = 5
TOLERANCE = 0.002        # seconds
DELAY_RANGE = (0.85, 1.15)
N_DELAYS = 61
G_MSUN_C3 = 4.925491e-6  # G * M_sun / c^3, seconds
MSUN_KG = 1.98847e30
MPLANCK_KG = 2.176434e-8


def _retry(call, tries=6):
    """GWOSC sometimes drops connections or answers 502/503/504: wait and try again."""
    for attempt in range(tries):
        try:
            r = call()
            if r.status_code in (429, 500, 502, 503, 504):
                raise requests.HTTPError(f"{r.status_code} from server", response=r)
            r.raise_for_status()
            return r
        except (requests.ConnectionError, requests.Timeout, requests.HTTPError) as e:
            code = getattr(getattr(e, "response", None), "status_code", None)
            if attempt == tries - 1 or (code is not None and code not in (429, 500, 502, 503, 504)):
                raise
            time.sleep(3 * (attempt + 1))


class HTTPRangeFile:
    """Read-only file object over HTTP range requests, so h5py fetches only what it reads."""

    def __init__(self, url, session, block=1 << 20):
        self.url, self.s, self.block, self.pos, self.cache = url, session, block, 0, {}
        r = _retry(lambda: session.head(url, allow_redirects=True, timeout=60))
        self.url = r.url
        self.size = int(r.headers["Content-Length"])

    def _block(self, i):
        if i not in self.cache:
            a = i * self.block
            b = min(self.size, a + self.block) - 1
            r = _retry(lambda: self.s.get(self.url, headers={"Range": f"bytes={a}-{b}", "Connection": "close"},
                                          timeout=120))
            self.cache[i] = r.content
        return self.cache[i]

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        n = max(0, min(n, self.size - self.pos))
        out = bytearray()
        while n > 0:
            i, off = divmod(self.pos, self.block)
            chunk = self._block(i)[off:off + n]
            out += chunk
            self.pos += len(chunk)
            n -= len(chunk)
        return bytes(out)

    def readinto(self, b):
        data = self.read(len(b))
        b[:len(data)] = data
        return len(data)

    def seek(self, pos, whence=0):
        self.pos = pos if whence == 0 else self.pos + pos if whence == 1 else self.size + pos
        return self.pos

    def tell(self):
        return self.pos

    def seekable(self):
        return True

    def readable(self):
        return True


def final_spin(m1, m2):
    """Remnant spin of a non-spinning binary (Buonanno, Kidder & Lehner 2008 fit)."""
    eta = m1 * m2 / (m1 + m2) ** 2
    return 2 * math.sqrt(3) * eta - 3.871 * eta ** 2 + 4.028 * eta ** 3


def echo_delay(mass_det, spin):
    return (4 * G_MSUN_C3 * mass_det * (1 + 1 / math.sqrt(1 - spin ** 2))
            * math.log(mass_det * MSUN_KG / MPLANCK_KG))


def _strain(url, gps, session):
    import h5py
    import numpy as np
    with h5py.File(HTTPRangeFile(url, session), "r") as f:
        ds = f["strain/Strain"]
        dt = float(ds.attrs["Xspacing"])
        t0 = float(f["meta/GPSstart"][()])
        i = int(round((gps - t0) / dt))
        w = int(HALF_WINDOW / dt)
        a, b = max(0, i - w), min(ds.shape[0], i + w)
        x = np.asarray(ds[a:b], dtype=float)
    return x, 1 / dt, (i - a)


def _whiten(x, fs):
    import numpy as np
    from scipy.signal import butter, sosfiltfilt, welch
    from scipy.signal.windows import tukey
    psd_f, psd = welch(x, fs=fs, nperseg=int(4 * fs))
    xf = np.fft.rfft(x * tukey(len(x), 0.02))
    f = np.fft.rfftfreq(len(x), 1 / fs)
    w = np.fft.irfft(xf / np.sqrt(np.interp(f, psd_f, psd) * fs / 2), n=len(x))
    w = sosfiltfilt(butter(8, [30, 400], btype="band", fs=fs, output="sos"), w)
    edge = int(4 * fs)
    w[:edge] = 0
    w[-edge:] = 0
    return w


def _good_span(x, i):
    """Largest stretch without missing data (NaN) that contains sample i."""
    import numpy as np
    bad = ~np.isfinite(x)
    if not bad.any():
        return 0, len(x)
    left = np.where(bad[:i])[0]
    right = np.where(bad[i:])[0]
    return (left[-1] + 1 if len(left) else 0), (i + right[0] if len(right) else len(x))


def _correlation(w, fs, i_gps):
    """Correlation series of the merger template with the data, in noise units."""
    import numpy as np
    from scipy.signal import fftconvolve, hilbert
    from scipy.signal.windows import tukey
    s = int(0.1 * fs)
    seg = np.abs(hilbert(w[i_gps - s:i_gps + s]))
    peak = i_gps - s + int(np.argmax(seg))
    a, b = peak - int(0.04 * fs), peak + int(0.02 * fs)
    tpl = w[a:b] * tukey(b - a, 0.2)
    corr = fftconvolve(w, tpl[::-1], mode="full")[len(tpl) - 1:]   # corr[t] = sum w[t+k] tpl[k]
    noise = np.std(np.concatenate([w[int(8 * fs):a - int(4 * fs)], w[b + int(4 * fs):-int(8 * fs)]]))
    return np.abs(corr) / (noise * np.linalg.norm(tpl)), a


def _scores(corrs, starts, fs, delays, offset):
    import numpy as np
    tol = int(TOLERANCE * fs)
    total = np.zeros(len(delays))
    for corr, a in zip(corrs, starts):
        for n in range(1, N_ECHOES + 1):
            idx = (a + offset + n * delays * fs).astype(int)
            total += np.array([corr[j - tol:j + tol + 1].max() for j in idx])
    return total


def search_event(meta, session):
    import numpy as np
    d = next(iter(_retry(lambda: session.get(meta["jsonurl"], timeout=60)).json()["events"].values()))
    files = {s["detector"]: s["url"] for s in d["strain"]
             if s["format"] == "hdf5" and s["sampling_rate"] == 4096 and s["duration"] == 4096}
    if not all(k in files for k in DETECTORS):
        return None
    m_det = meta["final_mass_source"] * (1 + meta["redshift"])
    spin = final_spin(meta["mass_1_source"], meta["mass_2_source"])
    pred = echo_delay(m_det, spin)
    delays = np.linspace(DELAY_RANGE[0] * pred, DELAY_RANGE[1] * pred, N_DELAYS)
    corrs, starts, fs = [], [], 4096.0
    for det in DETECTORS:
        x, fs, i = _strain(files[det], meta["GPS"], session)
        lo, hi = _good_span(x, i)
        if i - lo < 40 * fs or hi - i < 40 * fs:
            return None
        w = _whiten(x[lo:hi], fs)
        corr, a = _correlation(w, fs, i - lo)
        corrs.append(corr)
        starts.append(a)
    on = _scores(corrs, starts, fs, delays, 0)
    best = int(np.argmax(on))
    reach = int((N_ECHOES * delays[-1] + 0.1) * fs)
    room = min(len(c) for c in corrs)
    lo_off = -min(starts) + int(10 * fs)
    hi_off = room - max(starts) - reach - int(10 * fs)
    offs = [o for o in range(lo_off, hi_off, int(0.25 * fs)) if abs(o) > 3 * fs]
    bg = np.array([_scores(corrs, starts, fs, delays, o).max() for o in offs])
    p = (1 + int((bg >= on[best]).sum())) / (1 + len(bg))
    # correlation after the merger, for the plot: every 2 ms, out to 6 predicted echoes
    step, span = int(0.002 * fs), int(min(6 * pred + 0.2, 4.0) * fs)
    trace = [(k / fs, float(corrs[0][starts[0] + k]), float(corrs[1][starts[1] + k]))
             for k in range(0, span, step)]
    return {
        "event": meta["commonName"], "snr": meta["network_matched_filter_snr"],
        "final_mass_det": round(m_det, 1), "final_spin_est": round(spin, 2),
        "predicted_delay_s": round(pred, 4), "best_delay_s": round(float(delays[best]), 4),
        "echo_score": round(float(on[best]), 2), "background_median": round(float(np.median(bg)), 2),
        "background_trials": len(bg), "p_value": round(p, 3),
        "verdict": "Echo-like excess: worth a closer look" if p < 0.01 else "No echo found",
    }, trace


def fetch_echoes(out, events=EVENTS, log=print):
    """Write echoes.csv (one row per merger) and echo_trace.csv (the loudest one)."""
    session = requests.Session()
    session.headers["User-Agent"] = "space-census/1.0"
    catalog = _retry(lambda: session.get(GWOSC, timeout=60)).json()["events"]
    metas = {e["commonName"]: e for e in catalog.values()}
    rows, traces = [], {}
    for name in events:
        meta = metas.get(name)
        if not meta or not meta.get("final_mass_source"):
            log(f"  {name}: not in the catalog, skipped")
            continue
        log(f"  {name}: reading strain and searching for echoes...")
        try:
            res = search_event(meta, session)
        except Exception as e:  # one bad file should not stop the rest
            log(f"  {name}: failed ({type(e).__name__}: {e})")
            continue
        if not res:
            log(f"  {name}: data gaps near the merger, skipped")
            continue
        row, trace = res
        rows.append(row)
        traces[name] = trace
        log(f"  {name}: predicted delay {row['predicted_delay_s']} s, p = {row['p_value']}")
    if not rows:
        return []
    os.makedirs(out, exist_ok=True)
    with open(f"{out}/echoes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    loud = max(rows, key=lambda r: r["snr"])
    with open(f"{out}/echo_trace.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["event", "seconds_after_merger", "h1_correlation", "l1_correlation"])
        w.writerows([loud["event"], f"{t:.3f}", f"{a:.3f}", f"{b:.3f}"] for t, a, b in traces[loud["event"]])
    return rows


if __name__ == "__main__":
    import sys
    fetch_echoes(sys.argv[1] if len(sys.argv) > 1 else "space_census_data")
