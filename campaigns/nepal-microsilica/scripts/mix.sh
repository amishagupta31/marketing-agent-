set -e
cd /home/claude/v2
ffmpeg -v error -y -i tmp/ne_video.mp4 -i src/gomax_hook.mp4 -i src/gomax_scene1.mp4 -i src/gomax_scene2.mp4 -i src/ne_end.mp3 -filter_complex "
[1:a]asplit=2[h1][h2];
[h1]atrim=0:3,asetpts=PTS-STARTPTS,afade=t=out:st=2.7:d=0.3[a];
[2:a]atrim=0:8,asetpts=PTS-STARTPTS,volume=1.6[b];
[3:a]atrim=0:8,asetpts=PTS-STARTPTS,volume=1.6[c];
[h2]atrim=3:8,asetpts=PTS-STARTPTS,atempo=0.6,volume=0.25,apad,atrim=0:8.2[bed];
[4:a]adelay=50|50,volume=1.25,apad,atrim=0:8.2[vo];
[bed][vo]amix=inputs=2:normalize=0[d];
[a][b][c][d]concat=n=4:v=0:a=1,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[out]" -map 0:v -map "[out]" -c:v copy -c:a aac -b:a 192k -shortest final/GoMax_MicroSilica_Nepal_Reel_Nepali.mp4
ffmpeg -v error -y -i tmp/en_video.mp4 -i src/gomax_hook.mp4 -i src/gomax_scene2.mp4 -i /home/claude/reel/vo/en.mp3 -filter_complex "
[1:a]asplit=3[h1][h2][h3];
[h1]atrim=0:4.3,asetpts=PTS-STARTPTS,volume=0.55,aresample=44100,aformat=channel_layouts=stereo[a];
[2:a]atrim=0:4.9,asetpts=PTS-STARTPTS,volume=0.22,aresample=44100,aformat=channel_layouts=stereo[b];
[h2]atrim=4:8,asetpts=PTS-STARTPTS,volume=0.18,aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:3[c];
[h3]atrim=4.5:8,asetpts=PTS-STARTPTS,volume=0.2,aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:3.8[d];
[a][b][c][d]concat=n=4:v=0:a=1[bed];
[3:a]adelay=300|300,volume=1.3,aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:16[vo];
[bed][vo]amix=inputs=2:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[out]" -map 0:v -map "[out]" -c:v copy -c:a aac -b:a 192k -shortest final/GoMax_MicroSilica_Nepal_Reel_English.mp4
