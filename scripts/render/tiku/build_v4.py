import subprocess
SRC="/Users/sanidhi/Desktop/Gomax content and marketing/gomax/uploads/3-tiku-ads/GoMax_Tiku_Talsania_Ad_v6.mov"; V2="../tiku2/tiku1_v2_full.mp4"; D=16.4
pngs=["grad","lab","logoonly","c1","c2","c3","c4","c5"]
caps=[("c1",0.10,3.92),("c2",3.97,7.62),("c3",7.74,10.04),("c4",10.06,12.54),("c5",12.56,15.9)]
args=["ffmpeg","-v","error","-y","-ss","47.90","-t",str(D),"-i",SRC]
for p in pngs: args+=["-loop","1","-t",str(D),"-i",p+".png"]
F=["[0:v]crop=608:1080:560:0,scale=1080:1920:flags=lanczos,setsar=1,fps=30[v0]","[v0][1:v]overlay=0:0[a0]",
 "[2:v]format=rgba,fade=out:st=2.7:d=0.3:alpha=1[lab]","[a0][lab]overlay=0:0:enable='lt(t,3.0)'[a1]",
 "[3:v]format=rgba,fade=in:st=2.8:d=0.3:alpha=1[lg]","[a1][lg]overlay=0:0:enable='gte(t,2.8)'[a2]"]
prev="a2"
for i,(k,a,b) in enumerate(caps):
    n=4+i; F+=[f"[{n}:v]format=rgba,fade=in:st={a}:d=0.15:alpha=1[x{n}]",f"[{prev}][x{n}]overlay=0:0:enable='between(t,{a},{b})'[y{n}]"]; prev=f"y{n}"
F+=[f"[{prev}]fade=out:st=16.05:d=0.35,format=yuv420p[vout]","[0:a]afade=t=out:st=15.7:d=0.7[aout]"]
args+=["-filter_complex",";".join(F),"-map","[vout]","-map","[aout]","-c:v","libx264","-crf","17","-preset","slow","-r","30","-c:a","aac","-b:a","192k","-ar","48000","partA.mp4"]
subprocess.run(args,check=True)
subprocess.run(["ffmpeg","-v","error","-y","-ss","26.94","-i",V2,"-f","lavfi","-t","3.5","-i","anullsrc=r=48000:cl=stereo","-map","0:v","-map","1:a","-vf","fade=in:st=0:d=0.3","-c:v","libx264","-crf","17","-preset","slow","-r","30","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","partB.mp4"],check=True)
open("list.txt","w").write("file partA.mp4\nfile partB.mp4\n")
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","list.txt","-c","copy","-movflags","+faststart","tiku1_v4_full.mp4"],check=True)
subprocess.run(["ffmpeg","-v","error","-y","-i","tiku1_v4_full.mp4","-c:v","libx264","-crf","22","-maxrate","4M","-bufsize","8M","-preset","slow","-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart","tiku1_v4.mp4"],check=True)
ts=[0.5,2,5.5,9,13.5,17.5,19.5]
for t in ts: subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t),"-i","tiku1_v4_full.mp4","-frames:v","1","-vf","scale=300:-1",f"k_{t}.jpg"],check=True)
a=[];[a.extend(["-i",f"k_{t}.jpg"]) for t in ts]
subprocess.run(["ffmpeg","-v","error","-y",*a,"-filter_complex",f"hstack={len(ts)}","check.jpg"],check=True)
subprocess.run(["ffmpeg","-v","error","-y","-ss","9","-i","tiku1_v4.mp4","-frames:v","1","-q:v","3","tiku1_v4_poster.jpg"],check=True)
