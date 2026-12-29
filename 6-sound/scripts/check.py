"""Numerical checks for every WAV that has a metadata sidecar in ../meta.

usage: python check.py [id-prefix ...]

Per file: format, length, peak dBFS, DC offset, edge samples (one-shots), a step-discontinuity ("click") detector
and, for loops, three join measures:
  join_step   |x[0]-x[-1]| divided by the 99.9th percentile of all sample-to-sample steps (<1 = an ordinary step)
  join_hf     high-frequency (>5 kHz) energy in the 6 ms around the join / median over the file (<~3 = no click)
  join_lvl_db level of the last 200 ms vs the first 200 ms (a gap or jump would show here)
Results go to ../meta/_checks.json.
"""
import os, sys, json, glob
import numpy as np
import dsp

SR = dsp.SR


def frame_rms(x, w):
    m = len(x) // w
    return np.sqrt(np.mean(x[: m * w].reshape(m, w) ** 2, axis=1) + 1e-20)


def clicks(x, loop):
    """count sample steps that are huge compared with the local step size in the 3 ms before them."""
    d = np.diff(np.concatenate([x[-1:], x])) if loop else np.diff(x, prepend=0.0)
    a = np.abs(d)
    w = int(0.003 * SR)
    # local reference: mean |step| of the preceding window (cumsum trick)
    c = np.concatenate([[0], np.cumsum(a)])
    idx = np.arange(len(a))
    lo = np.maximum(idx - w, 0)
    ref = (c[idx] - c[lo]) / np.maximum(idx - lo, 1)
    peak = np.max(np.abs(x)) + 1e-12
    # (1) a big step out of near-silence (an element with no fade-in), or (2) a step 30x the local average step
    bad = ((a > 0.1 * peak) & (ref < 2e-3 * peak)) | ((a > 0.15 * peak) & (a > 30 * ref))
    pos = np.nonzero(bad)[0]
    # merge hits closer than 5 ms
    groups = []
    for p in pos:
        if not groups or p - groups[-1] > 0.005 * SR:
            groups.append(p)
    return [float(round(p / SR, 4)) for p in groups]


def lpc(x, order=32):
    r = np.array([np.dot(x[: len(x) - k], x[k:]) for k in range(order + 1)])
    a = np.zeros(order + 1); a[0] = 1.0; e = r[0] + 1e-12
    for i in range(1, order + 1):  # Levinson-Durbin
        k = -(r[i] + np.dot(a[1:i], r[i - 1:0:-1])) / e
        a[1:i + 1] = a[1:i + 1] + k * a[i - 1::-1][:i]
        e *= (1 - k * k)
    return a


def lpc_join(x, order=32, span=64, trials=300, seed=0):
    """prediction-error energy just after the join (history taken from the end of the file) relative to the
    median error at random positions inside the file. ~1 = the join is as predictable as any other point."""
    rr = np.random.default_rng(seed)
    mid = x[len(x) // 2 - 22050: len(x) // 2 + 22050]
    a = lpc(mid * np.hanning(len(mid)), order)
    xx = np.concatenate([x[-(order + 10):], x[: span + 10]])
    def err(seg):
        e = np.convolve(seg, a, "valid")
        return np.sqrt(np.mean(e[:span] ** 2))
    j = err(xx[10:10 + order + span])
    ref = [err(x[p:p + order + span]) for p in rr.integers(order, len(x) - order - span - 1, trials)]
    ref = np.array(ref)
    return float(j / (np.median(ref) + 1e-12)), float(np.percentile(ref, 99) / (np.median(ref) + 1e-12))


def check_file(path, meta):
    x, sr, ch, sw = dsp.read_wav(path)
    loop = meta.get("is_loop", False)
    peak = np.max(np.abs(x))
    res = {
        "id": meta["id"], "sr": sr, "channels": ch, "bits": sw * 8,
        "length_s": round(len(x) / sr, 3),
        "peak_dbfs": round(20 * np.log10(peak + 1e-12), 2),
        "dc_dbfs": round(20 * np.log10(abs(np.mean(x)) + 1e-12), 1),
        "rms_dbfs": round(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12), 1),
    }
    cl = clicks(x, loop)
    res["click_suspects"] = cl[:12]
    res["click_count"] = len(cl)
    if not loop:
        res["edge_first"] = round(abs(x[0]), 6)
        res["edge_last"] = round(abs(x[-1]), 6)
    else:
        d = np.abs(np.diff(x))
        p999 = np.percentile(d, 99.9) + 1e-12
        res["join_step"] = round(abs(x[0] - x[-1]) / p999, 3)
        hp = dsp.cfilt(x, ("hp", 5000, 0.707), ("hp", 5000, 0.707))
        w = int(0.006 * SR)
        fr = frame_rms(np.roll(hp, w // 2), w)  # frame 0 is centred on the join
        ref = np.sqrt(np.mean(fr ** 2)) + 1e-12  # normalise by the file's own HF level (robust to silent stretches)
        res["join_hf"] = round(float(fr[0] / ref), 3)
        res["join_hf_p99"] = round(float(np.percentile(fr, 99) / ref), 3)
        # level jump across the join vs level jumps across every other 100 ms boundary
        k = int(0.1 * SR)
        fl = 20 * np.log10(frame_rms(x, k) + np.sqrt(np.mean(x ** 2)) * 1e-3)
        steps = np.abs(np.diff(np.concatenate([fl, fl[:1]])))
        res["join_lvl_db"] = round(float(fl[0] - fl[-1]), 2)
        res["join_lvl_p99"] = round(float(np.max(steps[:-1])), 2)  # biggest jump at any other boundary
        file_db = 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
        res["join_silent_side"] = bool(min(fl[0], fl[-1]) < file_db - 40)
        if meta.get("loop", {}).get("bars"):  # music: compare the join with every other bar downbeat
            bars = meta["loop"]["bars"]
            bl = len(x) / bars
            hpr = np.roll(hp, w // 2)
            vals = [np.sqrt(np.mean(hpr[int(round(i * bl)): int(round(i * bl)) + w] ** 2)) / ref for i in range(1, bars)]
            res["join_hf_other_bars_max"] = round(float(max(vals)), 3)
        res["join_lpc"], res["join_lpc_p99"] = [round(v, 3) for v in lpc_join(x)]
        if meta.get("loop", {}).get("bars"):  # music: the same prediction test at every other downbeat
            bars = meta["loop"]["bars"]; bl = len(x) / bars
            vals = [lpc_join(np.roll(x, -int(round(i * bl))), trials=60)[0] for i in range(1, bars)]
            res["join_lpc_other_bars_max"] = round(float(max(vals)), 3)
            res["join_lpc_other_bars_median"] = round(float(np.median(vals)), 3)
        # second derivative continuity at join vs typical
        d2 = np.abs(np.diff(x, 2))
        j2 = abs(x[1] - 2 * x[0] + x[-1])
        res["join_curv"] = round(j2 / (np.percentile(d2, 99.9) + 1e-12), 3)
    ok = sr == 44100 and ch == 1 and abs(res["peak_dbfs"] + 3) < 0.1 and res["dc_dbfs"] < -50
    if not loop:
        ok = ok and res["edge_first"] < 1e-3 and res["edge_last"] < 1e-3
    else:
        ok = ok and res["join_step"] < 1.0 and (res["join_hf"] <= max(3.0, res["join_hf_p99"]) or res["join_hf"] <= 1.25 * res.get("join_hf_other_bars_max", 0)) and (res["join_lpc"] <= max(2.0, res["join_lpc_p99"]) or res["join_lpc"] <= 1.25 * res.get("join_lpc_other_bars_max", 0)) and (res["join_silent_side"] or abs(res["join_lvl_db"]) <= max(3.0, res["join_lvl_p99"]))
    res["pass"] = bool(ok)
    return res


def main(prefixes):
    metas = sorted(glob.glob(os.path.join(dsp.META_DIR, "*.json")))
    out_path = os.path.join(dsp.META_DIR, "_checks.json")
    allres = json.load(open(out_path)) if os.path.exists(out_path) else {}
    for mp in metas:
        if os.path.basename(mp).startswith("_"):
            continue
        meta = json.load(open(mp))
        if prefixes and not any(meta["id"].startswith(p) for p in prefixes):
            continue
        path = os.path.join(dsp.ROOT, meta["file"])
        if not os.path.exists(path):
            continue
        r = check_file(path, meta)
        allres[meta["id"]] = r
        extra = (f"join step={r['join_step']} hf={r['join_hf']}(p99 {r['join_hf_p99']}{' bars '+str(r.get('join_hf_other_bars_max')) if 'join_hf_other_bars_max' in r else ''}) lvl={r['join_lvl_db']}dB(max {r['join_lvl_p99']}{' silent-side' if r['join_silent_side'] else ''}) curv={r['join_curv']} lpc={r['join_lpc']}(p99 {r['join_lpc_p99']}{' bars med/max '+str(r.get('join_lpc_other_bars_median'))+'/'+str(r.get('join_lpc_other_bars_max')) if 'join_lpc_other_bars_max' in r else ''})"
                 if meta.get("is_loop") else f"edges={r['edge_first']:.1e}/{r['edge_last']:.1e}")
        print(f"{'OK ' if r['pass'] else 'BAD'} {r['id']:<28} {r['length_s']:>7.2f}s pk={r['peak_dbfs']:>6} rms={r['rms_dbfs']:>6} "
              f"dc={r['dc_dbfs']:>6} clicks={r['click_count']} {r['click_suspects'][:4]} {extra}")
    json.dump(allres, open(out_path, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
