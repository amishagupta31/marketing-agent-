# add a power music bed under an existing reel, ducked under its own audio. usage: in out bed
import sys,subprocess
i,o,bed=sys.argv[1:4]; vol=sys.argv[4] if len(sys.argv)>4 else "0.10"
T=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',i],capture_output=True,text=True).stdout)
fc=(f"[0:a]asplit[a][k];[1:a]volume={vol},afade=t=in:d=0.3,afade=t=out:st={T-0.6}:d=0.6[m];"
    f"[m][k]sidechaincompress=threshold=0.015:ratio=14:attack=8:release=280[d];[a][d]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.84:level=false[out]")
subprocess.run(['ffmpeg','-y','-v','error','-i',i,'-stream_loop','-1','-i',bed,'-filter_complex',fc,'-map','0:v','-map','[out]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(T),o],check=True)
