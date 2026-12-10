#!/usr/bin/env python3
"""Sticker-style reel builder (v2 design, 10 Dec 2026).
shots: list of (source, start, dur, zoom, overlay) ; overlay = (kind, text, chip) or None
Ends with a blurred-last-frame end card (white card, logo, question, options)."""
import os, subprocess, urllib.parse, shutil

P = os.path.dirname(os.path.abspath(__file__))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
for f, src in (("logo_white.png", "../factory/logo_white.png"), ("logo.png", "../../../control-room/media/logo.png")):
    if not os.path.exists(f"{P}/{f}"):
        shutil.copy(os.path.join(P, src), f"{P}/{f}")


def sh(*a):
    subprocess.run(list(a), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def ov(out, k, t="", c="", o=""):
    q = urllib.parse.urlencode({"k": k, "t": t, "c": c, "o": o})
    sh(CHROME, "--headless=new", "--hide-scrollbars", "--disable-gpu", "--default-background-color=00000000",
       "--window-size=1080,1920", "--virtual-time-budget=5000", f"--screenshot={out}", f"file://{P}/ov.html?{q}")


def build(name, shots, end_q, end_opts, hdr=False):
    d = f"{P}/{name}"
    os.makedirs(d, exist_ok=True)
    segs = []
    for i, (src, ss, dur, zoom, o) in enumerate(shots, 1):
        z = f"crop=iw/{zoom}:ih/{zoom}:(iw-iw/{zoom})/2:(ih-ih/{zoom})*0.6," if zoom and zoom != 1 else ""
        col = "colorspace=all=bt709:iall=bt2020:fast=1," if hdr else ""
        vf = (f"{z}scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,"
              f"{col}unsharp=5:5:0.5,eq=contrast=1.05:saturation=1.08,fps=30,format=yuv420p")
        seg = f"{d}/s{i}.mp4"
        if o:
            png = f"{d}/o{i}.png"
            ov(png, *o)
            sh("ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(ss), "-t", str(dur), "-i", src, "-i", png,
               "-filter_complex", f"[0:v]{vf}[b];[b][1]overlay=enable='gte(t,0.12)',format=yuv420p[v]",
               "-map", "[v]", "-map", "0:a:0?", "-af", "aresample=48000,aformat=channel_layouts=stereo",
               "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-c:a", "aac", "-b:a", "160k", seg)
        else:
            sh("ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(ss), "-t", str(dur), "-i", src, "-vf", vf,
               "-af", "aresample=48000,aformat=channel_layouts=stereo", "-c:v", "libx264", "-crf", "18",
               "-preset", "fast", "-c:a", "aac", "-b:a", "160k", seg)
        segs.append(seg)
    # end card on the blurred last frame
    last = segs[-1]
    sh("ffmpeg", "-nostdin", "-v", "error", "-y", "-sseof", "-0.1", "-i", last, "-frames:v", "1", f"{d}/last.png")
    ov(f"{d}/end.png", "end", end_q, "", "|".join(end_opts))
    sh("ffmpeg", "-nostdin", "-v", "error", "-y", "-loop", "1", "-t", "3.2", "-i", f"{d}/last.png", "-i", f"{d}/end.png",
       "-f", "lavfi", "-t", "3.2", "-i", "anullsrc=r=48000:cl=stereo",
       "-filter_complex", "[0]boxblur=24:2,eq=brightness=-0.12:saturation=0.8,fps=30[bg];[bg][1]overlay,format=yuv420p[v]",
       "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-shortest", f"{d}/send.mp4")
    segs.append(f"{d}/send.mp4")
    with open(f"{d}/list.txt", "w") as f:
        f.writelines(f"file '{s}'\n" for s in segs)
    sh("ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{d}/list.txt", "-c", "copy", f"{d}/base.mp4")
    out = f"{d}/{name}.mp4"
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{d}/base.mp4"],
                                 capture_output=True, text=True).stdout)
    sh("ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"{d}/base.mp4", "-c:v", "libx264", "-crf", "20", "-preset", "medium",
       "-af", f"afade=t=in:d=0.3,afade=t=out:st={total-2:.2f}:d=1.5,loudnorm=I=-16:TP=-1.5", "-c:a", "aac", "-b:a", "160k",
       "-movflags", "+faststart", out)
    return out
