#!/usr/bin/env python3
"""Verify exact delivery specs of a rendered MP4: size, constant fps, exact frame count, audio channels, non-black ends.

Usage:
  python3 scripts/verify_spec.py film.mp4 --width 1920 --height 1080 --fps 30 --frames 900 --channels 2

Uses `ffprobe -count_frames` (counts decoded frames, not just container metadata) and decodes the first
and last frames via ffmpeg to check they are neither near-black nor pure white flashes.
"""
import argparse
import io
import json
import subprocess
import sys

from PIL import Image


def run(cmd):
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(f"command failed ({p.returncode}): {' '.join(cmd)}\n{p.stderr.decode('utf-8', 'ignore')[:600]}")
    return p.stdout


def parse_rate(s):
    if not s or s == "0/0":
        return 0.0
    a, b = s.split("/")
    return float(a) / float(b) if float(b) else 0.0


def frame_stats(video, index):
    vf = f"select=eq(n\\,{max(0, int(index))})"
    raw = run(["ffmpeg", "-v", "error", "-i", video, "-vf", vf, "-frames:v", "1",
               "-f", "image2pipe", "-vcodec", "png", "-"])
    if not raw:
        raise RuntimeError(f"no frame decoded at index {index}")
    im = Image.open(io.BytesIO(raw)).convert("RGB").resize((96, 54))
    buf = im.tobytes()
    luma = [0.2126 * buf[i] + 0.7152 * buf[i + 1] + 0.0722 * buf[i + 2] for i in range(0, len(buf), 3)]
    return sum(luma) / len(luma), max(luma)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--width", type=int, default=None)
    ap.add_argument("--height", type=int, default=None)
    ap.add_argument("--fps", type=float, default=None)
    ap.add_argument("--frames", type=int, default=None)
    ap.add_argument("--channels", type=int, default=None)
    ap.add_argument("--allow-black-ends", action="store_true", help="skip first/last frame non-black check when the brief explicitly wants black")
    args = ap.parse_args()

    info = json.loads(run(["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-show_format", "-of", "json", args.video]).decode("utf-8"))
    vstreams = [s for s in info.get("streams", []) if s.get("codec_type") == "video"]
    astreams = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
    fails = []
    if not vstreams:
        print("FAIL: no video stream")
        sys.exit(1)
    v = vstreams[0]

    w, h = int(v.get("width", 0)), int(v.get("height", 0))
    if args.width is not None and w != args.width:
        fails.append(f"width {w} != {args.width}")
    if args.height is not None and h != args.height:
        fails.append(f"height {h} != {args.height}")

    r_fps = parse_rate(v.get("r_frame_rate", "0/0"))
    avg_fps = parse_rate(v.get("avg_frame_rate", "0/0"))
    fps_ok = True
    if args.fps is not None:
        fps_ok = abs(r_fps - args.fps) < 1e-3 and abs(avg_fps - args.fps) < 0.02
        if not fps_ok:
            fails.append(f"fps r_frame_rate={r_fps:.4f}, avg_frame_rate={avg_fps:.4f}, expected constant {args.fps}")

    n_read = int(v.get("nb_read_frames") or v.get("nb_frames") or 0)
    if args.frames is not None and n_read != args.frames:
        fails.append(f"decoded video frame count nb_read_frames={n_read} != {args.frames}")
    exp_frames = args.frames or n_read

    ach = astreams[0].get("channels") if astreams else None
    if args.channels is not None:
        if ach != args.channels:
            fails.append(f"audio channels={ach} != {args.channels} (audio streams: {len(astreams)})")

    end_info = "skipped"
    if not args.allow_black_ends and n_read > 1:
        m0, mx0 = frame_stats(args.video, 0)
        m1, mx1 = frame_stats(args.video, n_read - 1)
        end_info = f"first_mean={m0:.1f} (max {mx0:.0f}), last_mean={m1:.1f} (max {mx1:.0f})"
        if m0 < 8.0 and mx0 < 24:
            fails.append(f"first frame looks black/empty ({end_info})")
        if m1 < 8.0 and mx1 < 24:
            fails.append(f"last frame looks black/faded-out ({end_info})")
        if m0 > 248 and m1 > 248:
            fails.append(f"both first and last frames are pure white flashes ({end_info})")

    print(f"video: {w}x{h}, r_frame_rate={v.get('r_frame_rate')}, avg_frame_rate={v.get('avg_frame_rate')}, "
          f"decoded_frames={n_read}, video_dur={v.get('duration')}s, codec={v.get('codec_name')}")
    print(f"audio: channels={ach}, codec={astreams[0].get('codec_name') if astreams else None}, "
          f"duration={astreams[0].get('duration') if astreams else None}s")
    print(f"ends: {end_info}")
    if fails:
        for f in fails:
            print("FAIL:", f)
        sys.exit(1)
    print("PASS: delivery spec verified")


if __name__ == "__main__":
    main()
