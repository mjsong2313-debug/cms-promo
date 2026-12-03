#!/usr/bin/env python3
"""쇼츠 조립(FFmpeg, AI 토큰 0): 클립 이어붙이기 + 음성 + 자막 번인 → 1080x1920 mp4.
사용: shorts_build.py <작업폴더> <출력.mp4>   (폴더에: clip*.mp4 (정렬순), voice.mp3, subs.srt(선택))"""
import sys,glob,os,subprocess,tempfile
d,out=sys.argv[1],sys.argv[2]
clips=sorted(glob.glob(f'{d}/clip*.mp4')); assert clips,'clip*.mp4 없음'
lst=tempfile.NamedTemporaryFile('w',suffix='.txt',delete=False); [lst.write(f"file '{os.path.abspath(c)}'\n") for c in clips]; lst.close()
vf='scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30'
if os.path.exists(f'{d}/subs.srt'): vf+=f",subtitles={d}/subs.srt:force_style='FontSize=14,Alignment=2,MarginV=120'"
cmd=['ffmpeg','-y','-f','concat','-safe','0','-i',lst.name]+(['-i',f'{d}/voice.mp3'] if os.path.exists(f'{d}/voice.mp3') else [])+['-vf',vf,'-c:v','libx264','-preset','veryfast','-crf','23','-c:a','aac','-shortest','-movflags','+faststart',out]
subprocess.run(cmd,check=True)
