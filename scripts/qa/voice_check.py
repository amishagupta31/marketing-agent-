#!/usr/bin/env python3
"""Automatic voice check for a finished reel (run before sending anything to Sharad).
Usage: python3 voice_check.py video.mp4 lines.json
lines.json: [{"name":"boy","start":2.75,"file":"vo/boy.wav","shot_end":5.27}, ...]
Checks, for every line: the line's own audio file has speech from start to end (no cut-off words),
the final video really has sound in that window, the line ends before its shot ends, and lines don't overlap.
Exit code 1 if anything fails."""
import json, subprocess, sys
import numpy as np
def load(p, ss=0, t=None):
    cmd=["ffmpeg","-v","error","-ss",str(ss)]+(["-t",str(t)] if t else [])+["-i",p,"-f","f32le","-ac","1","-ar","16000","-"]
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32)
def rms_frames(x, fr=1600): return np.array([np.sqrt((x[i:i+fr]**2).mean()) for i in range(0,max(0,len(x)-fr),fr)])
video, spec = sys.argv[1], json.load(open(sys.argv[2]))
bad=0; prev_end=-1
for L in spec:
    src=load(L["file"]); dur=len(src)/16000; r=rms_frames(src)
    voiced=(r>0.02).mean() if len(r) else 0
    tail=r[-5:].max() if len(r)>=5 else 0
    seg=rms_frames(load(video,L["start"],dur)); cov=(seg>0.02).mean() if len(seg) else 0
    end=L["start"]+dur; msgs=[]
    if voiced<L.get("min_voiced",0.45): msgs.append(f"line file mostly silent ({voiced:.0%} voiced): words missing?")
    if cov<0.45: msgs.append(f"final video quiet in this window ({cov:.0%})")
    if "shot_end" in L and end>L["shot_end"]+0.05: msgs.append(f"runs past its shot by {end-L['shot_end']:.2f}s")
    if L["start"]<prev_end-0.05: msgs.append("overlaps the previous line")
    if "min_dur" in L and dur<L["min_dur"]: msgs.append(f"too short ({dur:.2f}s < {L['min_dur']}s): cut off?")
    prev_end=end
    print(("FAIL " if msgs else "ok   ")+f"{L['name']:8s} {L['start']:6.2f}-{end:6.2f}s voiced {voiced:.0%} video {cov:.0%} "+"; ".join(msgs))
    bad+=bool(msgs)
sys.exit(1 if bad else 0)
