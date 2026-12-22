"""Make the music-led versions of the winter films.

The original edit was paced for a music-only screening.  This pass gives the
five gifts, eight album photos, and the final letter enough screen time while
keeping the original rendered frames.  The final mix intentionally contains
only the supplied score.  No narration or added sound effects are mixed into
the release videos.
"""
from __future__ import annotations

import json
import math
import subprocess as sp
from pathlib import Path

import numpy as np
import soundfile as sf

from winter_score import P, D, FPS, full, short, TITLES

VOICE_DIR = P / "audio" / "voiceover_segments"
SR = 44_100
INCLUDE_NARRATION = False
GIFT_TRANSITION = 0.18


def segments(which: str):
    film = full() if which == "full" else short()
    result = []
    cursor = 0
    for cut in film:
        start = cursor / FPS
        end = (cursor + cut.n) / FPS
        # Keep the original camera motion and add a still hold after the
        # action. This preserves the score's beat relationship.
        if cut.name == "album" and which == "full":
            page_frames = [0, 273, 546, 819, cut.n]
            for a, b in zip(page_frames, page_frames[1:]):
                result.append({"name": cut.name, "source_start": start + a / FPS,
                               "source_end": start + b / FPS,
                               "factor": 1.0, "hold": 2.5})
        else:
            hold = 0.0
            if cut.name.startswith("gift"):
                hold = 2.0 if which == "full" else 2.25
            if which == "full" and cut.name == "signed":
                hold = 18.0
            result.append({"name": cut.name, "source_start": start,
                           "source_end": end, "factor": 1.0, "hold": hold})
        cursor += cut.n
    out = 0.0
    for row in result:
        row["output_start"] = out
        out += (row["source_end"] - row["source_start"]) * row["factor"] + row.get("hold", 0.0)
        row["output_end"] = out
    return result, out


def map_time(rows, source_seconds: float) -> float:
    for row in rows:
        if row["source_start"] <= source_seconds <= row["source_end"]:
            return row["output_start"] + (source_seconds - row["source_start"]) * row["factor"]
    return rows[-1]["output_end"]


def run_video(which: str, rows, work: Path):
    source = D / f"{TITLES[which]}.mp4"
    target_duration = sum(
        (row['source_end'] - row['source_start']) * row['factor'] + row.get('hold', 0.0)
        for row in rows
    )
    filters = []
    labels = []
    for i, row in enumerate(rows):
        label = f"v{i}"
        chain = (f"[0:v]trim=start={row['source_start']:.6f}:end={row['source_end']:.6f},"
                 f"setpts=(PTS-STARTPTS)*{row['factor']:.8f}")
        if row.get("hold", 0):
            # Keep the proven, decoder-friendly hold construction.  The
            # source shots themselves carry the motion and the hold is only
            # used to keep each gift, photo page, and letter readable.
            chain += f",tpad=stop_mode=clone:stop_duration={row['hold']:.3f}"
        filters.append(chain + f"[{label}]")
        labels.append(f"[{label}]")
    # Finish at 30 fps with a closed GOP. The 60 Hz render is useful for
    # grading and motion, but a 30 Hz delivery is much more reliable on
    # mobile and web decoders at high-detail shot changes.
    # Dissolve only the gift-to-next-shot boundaries. A short overlap keeps
    # the reveal from snapping from a held frame into a new composition.
    joined = []
    i = 0
    transitions = 0
    while i < len(rows):
        row = rows[i]
        smooth_boundary = (
            row['name'].startswith('gift') or
            (row['name'] == 'album' and i + 1 < len(rows) and rows[i + 1]['name'] == 'album')
        )
        if smooth_boundary and i + 1 < len(rows):
            previous_duration = (row['source_end'] - row['source_start']) * row['factor'] + row.get('hold', 0.0)
            filters.append(
                f"[v{i}][v{i+1}]xfade=transition=fade:duration={GIFT_TRANSITION:.3f}:"
                f"offset={previous_duration-GIFT_TRANSITION:.3f}[gift{i}]"
            )
            joined.append(f"[gift{i}]")
            transitions += 1
            i += 2
        else:
            joined.append(f"[v{i}]")
            i += 1
    filters.append("".join(joined) + f"concat=n={len(joined)}:v=1:a=0[v60]")
    # Restore the original programmed duration after each dissolve overlap.
    if transitions:
        filters.append(f"[v60]tpad=stop_mode=clone:stop_duration={transitions*GIFT_TRANSITION:.3f}[vhold]")
        filters.append(
            f"[vhold]fps=30,trim=duration={target_duration:.6f},setpts=PTS-STARTPTS[vout]"
        )
    else:
        filters.append(
            f"[v60]fps=30,trim=duration={target_duration:.6f},setpts=PTS-STARTPTS[vout]"
        )
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(source),
           "-filter_complex", ";".join(filters), "-map", "[vout]",
           "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-profile:v", "high", "-level", "4.0",
           "-x264-params", "open-gop=0:keyint=60:min-keyint=60:scenecut=0:bframes=2",
           "-maxrate", "12M", "-bufsize", "24M",
           "-pix_fmt", "yuv420p", "-r", "30", "-movflags", "+faststart", str(work)]
    sp.run(cmd, check=True)


def add_tone(dst, start, duration, freqs, gain, decay=4.0):
    a = np.arange(max(1, int(duration * SR)), dtype=np.float32) / SR
    env = np.exp(-decay * a / max(duration, .01))
    wave = sum(np.sin(2 * np.pi * f * a) for f in freqs) / len(freqs)
    first = max(0, int(start * SR))
    last = min(len(dst), first + len(a))
    if last <= first:
        return
    count = last - first
    dst[first:last] += gain * wave[:count] * env[:count]


def mix_audio(duration: float, out: Path):
    # Keep the supplied BGM at its original tempo.  If the picture is longer
    # than the score, loop the score at a clean file boundary and trim it to
    # the exact final picture duration.  The release mix has no narration and
    # no added sound effects.
    filters = [
        f"[0:a]atrim=duration={duration:.3f},asetpts=PTS-STARTPTS,"
        "volume=0.34,alimiter=limit=0.96[aout]"
    ]
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-stream_loop", "-1",
           "-i", str(P / "audio" / "star.m4a"), "-filter_complex", ";".join(filters),
           "-map", "[aout]", "-t", f"{duration:.3f}", "-c:a", "aac",
           "-b:a", "192k", "-ar", str(SR), str(out)]
    sp.run(cmd, check=True)


def main():
    for which in ("full", "short"):
        rows, duration = segments(which)
        work = D / f"{TITLES[which]}_immersive_video.mp4"
        audio = D / f"{TITLES[which]}_immersive_audio.m4a"
        out = D / f"{TITLES[which]}.mp4"
        run_video(which, rows, work)
        mix_audio(duration, audio)
        cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(work), "-i", str(audio),
               "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "copy",
               "-t", f"{duration:.3f}", "-movflags", "+faststart", str(out)]
        sp.run(cmd, check=True)
        print(which, round(duration, 2), out, flush=True)


if __name__ == "__main__":
    main()
