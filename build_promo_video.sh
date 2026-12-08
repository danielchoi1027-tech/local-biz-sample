#!/usr/bin/env bash
# 밀도 홍보영상 15초 (1080x1920, 9:16) — 켄번즈 모션 + 자막 + BGM
set -e
cd "$(dirname "$0")"

ffmpeg -y -hide_banner -loglevel error \
  -loop 1 -framerate 30 -t 4   -i img/v1.jpg \
  -loop 1 -framerate 30 -t 4   -i img/v2.jpg \
  -loop 1 -framerate 30 -t 3.5 -i img/v3.jpg \
  -loop 1 -framerate 30 -t 3.5 -i video/endcard.png \
  -loop 1 -framerate 30 -t 15  -i video/gradient.png \
  -loop 1 -framerate 30 -t 15  -i video/cap1.png \
  -loop 1 -framerate 30 -t 15  -i video/cap2.png \
  -loop 1 -framerate 30 -t 15  -i video/cap3.png \
  -i bgm.mp3 \
  -filter_complex "\
[0:v]scale=1620:2880:flags=lanczos,zoompan=z='1+0.00085*on':x='iw/2-(iw/zoom/2)':y='min(ih-ih/zoom,ih*0.55-(ih/zoom/2))':d=1:s=1080x1920:fps=30,setsar=1,trim=duration=4,setpts=PTS-STARTPTS[v0];\
[1:v]scale=1620:2880:flags=lanczos,zoompan=z='1.08':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*max(0,min(1,0.80-0.55*on/120))':d=1:s=1080x1920:fps=30,setsar=1,trim=duration=4,setpts=PTS-STARTPTS[v1];\
[2:v]scale=1620:2880:flags=lanczos,zoompan=z='max(1.12-0.001*on,1.0)':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.5':d=1:s=1080x1920:fps=30,setsar=1,trim=duration=3.5,setpts=PTS-STARTPTS[v2];\
[3:v]scale=1620:2880:flags=lanczos,zoompan=z='1+0.0004*on':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*0.5':d=1:s=1080x1920:fps=30,setsar=1,trim=duration=3.5,setpts=PTS-STARTPTS[v3];\
[v0][v1][v2][v3]concat=n=4:v=1:a=0[base];\
[base][4:v]overlay=0:0[g0];\
[5:v]format=rgba,fade=t=in:st=0.5:d=0.6:alpha=1,fade=t=out:st=3.1:d=0.6:alpha=1[c1];\
[6:v]format=rgba,fade=t=in:st=4.4:d=0.6:alpha=1,fade=t=out:st=6.9:d=0.6:alpha=1[c2];\
[7:v]format=rgba,fade=t=in:st=8.4:d=0.6:alpha=1,fade=t=out:st=10.6:d=0.6:alpha=1[c3];\
[g0][c1]overlay=0:0:enable='between(t,0.45,3.75)'[g1];\
[g1][c2]overlay=0:0:enable='between(t,4.35,7.55)'[g2];\
[g2][c3]overlay=0:0:enable='between(t,8.35,11.25)',scale=out_range=tv:in_range=full,format=yuv420p,setparams=range=limited[outv];\
[8:a]atrim=0:15,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=1.2,afade=t=out:st=13.2:d=1.8,volume=0.85[aout]" \
  -map "[outv]" -map "[aout]" \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 160k -ac 2 -ar 44100 \
  -t 15 -movflags +faststart \
  promo-sample-9x16.mp4

ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate \
  -of default=noprint_wrappers=1 promo-sample-9x16.mp4
