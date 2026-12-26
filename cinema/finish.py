"""Assemble the four UE shutter samples, optical callback, print diffusion, BT.709 display."""

import sys, os, math, time, subprocess, concurrent.futures, cv2 as cv, numpy as np
from pathlib import Path

cv.setNumThreads(1)


def mix(a, b, t):
    return a * (1 - t) + b * t


def ramp(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def capture(folder, i):
    total = None
    for j, w in enumerate([0.218, 0.282, 0.282, 0.218]):
        p = folder / f"{i:04}_{j}.png"
        st = time.time()
        while not p.is_file() or p.stat().st_size < 1024:
            if time.time() - st > 660:
                raise FileNotFoundError(p)
            time.sleep(0.77)
        for n in range(12):
            raw = cv.imread(str(p))
            if raw is not None:
                break
            time.sleep(0.29)
        assert raw is not None, (i, j)
        if total is None:
            total = np.zeros_like(raw, dtype=np.float32)
        cv.accumulateWeighted(
            cv.multiply(raw, raw, dtype=cv.CV_32F),
            total,
            w / (w + sum([0.218, 0.282, 0.282, 0.218][:j])),
        )
    return cv.convertScaleAbs(cv.sqrt(total))


def develop(im, i):
    h, w = im.shape[:2]
    sm = cv.resize(im, (w // 4, h // 4), interpolation=cv.INTER_AREA)
    # Wide layer lights the air very slightly. Narrow, amber-weighted layer retains local glass detail.
    lum = cv.cvtColor(sm, cv.COLOR_BGR2GRAY).astype("f") * 0.0039215686
    a = np.clip((lum - 0.63) / 0.37, 0.0, 1.0)
    y = cv.GaussianBlur(a * a, (0, 0), 2.6)
    x = cv.GaussianBlur(
        cv.resize(a, (w // 16, h // 16), interpolation=cv.INTER_AREA), (0, 0), 3.1
    )
    v = 17 * y + 21 * cv.resize(x, (w // 4, h // 4), interpolation=cv.INTER_LINEAR)
    # Tint the halation with the change in the room lights.
    t = max(ramp(387, 466, i), ramp(147, 175, i) * (1 - ramp(178, 241, i)))
    halo = (
        v[:, :, None] * np.array([1.04 - 0.53 * t, 0.92 - 0.12 * t, 0.78 + 0.34 * t], dtype="f")
    ).astype(np.uint8)
    glow = cv.resize(halo, (w, h), interpolation=cv.INTER_LINEAR)
    return cv.addWeighted(im, 1.0, glow, 1.0, 0.0)


def frame(folder, i):
    im = capture(folder, i)
    if i >= 826:
        cold = capture(folder, i - 840)
        x = ramp(826, 839.92, i)
        im = cv.addWeighted(im, 1 - x, cold, x, 4.0 * math.sin(math.pi * x))
    return develop(im, i)


def printfilm(folder, output):
    cmd = [
        "ffmpeg",
        "-n",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-r",
        "30",
        "-s",
        "1440x2560",
        "-i",
        "pipe:0",
        "-vf",
        "scale=1440:2560:out_color_matrix=bt709:flags=spline+accurate_rnd,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "8",
        "-preset",
        "fast",
        "-crf",
        "15.3",
        "-g",
        "60",
        "-movflags",
        "+faststart",
        output,
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            tasks = {}
            for i in range(840):
                if i == 0:
                    for j in range(6):
                        tasks[j] = pool.submit(frame, folder, j)
                im = tasks.pop(i).result()
                if i + 6 < 840:
                    tasks[i + 6] = pool.submit(frame, folder, i + 6)
                if i % 30 == 0:
                    print(time.strftime("%T"), i, flush=True)
                p.stdin.write(memoryview(im))
    finally:
        p.stdin.close()
    assert p.wait() == 0


if __name__ == "__main__":
    printfilm(Path(sys.argv[1]), sys.argv[2])
