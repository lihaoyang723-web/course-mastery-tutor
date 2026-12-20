#!/usr/bin/env python3
"""
Dual-track per-sentence TTS synthesizer for cinematic lecture videos.
Reads script.json (with separate `caption` and `spoken` fields), generates
per-sentence MP3 clips via edge_tts, measures exact durations via afinfo/ffprobe,
and outputs timeline.json for audio-locked video rendering.
"""
import argparse
import asyncio
import json
import os
import re
import subprocess
import sys

try:
    import edge_tts
except ImportError:
    edge_tts = None


def get_audio_duration(path: str) -> float:
    # Try macOS afinfo first, then ffprobe
    try:
        out = subprocess.check_output(["afinfo", path], text=True, stderr=subprocess.DEVNULL)
        m = re.search(r"estimated duration:\s*([0-9.]+)\s*sec", out)
        if m:
            return float(m.group(1))
    except Exception:
        pass
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            path,
        ],
        text=True,
    ).strip()
    return float(out)


async def synth_one(sem: asyncio.Semaphore, out_dir: str, cid: str, spoken: str, voice: str, rate: str):
    out_mp3 = os.path.abspath(os.path.join(out_dir, f"{cid}.mp3"))
    async with sem:
        comm = edge_tts.Communicate(spoken, voice=voice, rate=rate)
        await comm.save(out_mp3)
    return cid, out_mp3


async def run_all(entries, out_dir: str, voice: str, rate: str, concurrency: int):
    os.makedirs(out_dir, exist_ok=True)
    sem = asyncio.Semaphore(concurrency)
    tasks = [
        synth_one(sem, out_dir, item["id"], item["spoken"], voice, rate)
        for item in entries
    ]
    await asyncio.gather(*tasks)


def main():
    parser = argparse.ArgumentParser(description="Synthesize dual-track per-sentence TTS audio and timeline.")
    parser.add_argument("--input", required=True, help="Path to script.json")
    parser.add_argument("--out-dir", required=True, help="Directory to write MP3 clips")
    parser.add_argument("--timeline", required=True, help="Output timeline.json path")
    parser.add_argument("--voice", default="zh-CN-YunyangNeural", help="edge_tts voice name")
    parser.add_argument("--rate", default="+0%", help="Speech rate offset (e.g. +0%%, +5%%)")
    parser.add_argument("--concurrency", type=int, default=3, help="Max concurrent TTS connections")
    args = parser.parse_args()

    if edge_tts is None:
        print("ERROR: `edge_tts` is not installed. Install it with: pip install edge-tts", file=sys.stderr)
        raise SystemExit(1)

    with open(args.input, "r", encoding="utf-8") as f:
        entries = json.load(f)

    asyncio.run(run_all(entries, args.out_dir, args.voice, args.rate, args.concurrency))

    clips = []
    t_cursor = 0.0
    for item in entries:
        cid = item["id"]
        mp3_path = os.path.abspath(os.path.join(args.out_dir, f"{cid}.mp3"))
        dur = get_audio_duration(mp3_path)
        pause = float(item.get("pause_after", 0.35))
        start = round(t_cursor, 4)
        end = round(t_cursor + dur, 4)
        display_end = round(t_cursor + dur + pause, 4)
        clips.append(
            {
                "id": cid,
                "path": mp3_path,
                "caption": item["caption"],
                "spoken": item["spoken"],
                "highlights": item.get("highlights", []),
                "start": start,
                "duration": round(dur, 4),
                "end": end,
                "display_end": display_end,
            }
        )
        t_cursor += dur + pause

    manifest = {
        "voice": args.voice,
        "rate": args.rate,
        "total_duration": round(t_cursor, 4),
        "clips": clips,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.timeline)), exist_ok=True)
    with open(args.timeline, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"Synthesized {len(clips)} clips ({args.voice}), total_duration = {t_cursor:.2f}s -> {args.timeline}")


if __name__ == "__main__":
    main()
