import subprocess,sys,glob,os,json
F="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
S="/mnt/user-data/uploads/Desktop/영어쇼츠_유튜브/업로드용_압축"
def run(*a): subprocess.run(["ffmpeg","-y","-loglevel","error",*a],check=True)
def pick_music(name):
    fs=sorted(glob.glob('/home/claude/music/*.mp3')); u='/home/claude/music/used.txt'
    m={}
    if os.path.exists(u):
        for l in open(u).read().split('\n'):
            if '|' in l: m[l.split('|')[0]]=l.split('|')[1]
    if name in m: return m[name]
    cnt={f:0 for f in fs}
    for v in m.values():
        if v in cnt: cnt[v]+=1
    f=min(fs,key=lambda x:cnt[x]); open(u,'a').write(f'{name}|{f}\n'); return f
def esc(s): return s.replace("'","’").replace(":","\\:")
def build(name,src,hook,cuts,cta,outdir="/home/claude/tt/out"):
    os.makedirs(outdir,exist_ok=True); segs=[]
    for i,(ss,d) in enumerate(cuts):
        o=f"/home/claude/tt/{name}_a{i}.mp4"
        vf="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,zoompan=z='1+0.0015*on':d=1:s=1080x1920:fps=30" if False else "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30"
        if i==0: vf+=f",drawtext=fontfile={F}:text='{esc(hook)}':fontcolor=0xffd166:fontsize=72:x=(w-text_w)/2:y=330:borderw=7:bordercolor=black"
        run("-ss",str(ss),"-t",str(d),"-i",f"{S}/{src}.mp4","-vf",vf,"-an","-c:v","libx264","-pix_fmt","yuv420p","-preset","veryfast",o); segs.append(o)
    o=f"/home/claude/tt/{name}_cta.mp4"
    run("-f","lavfi","-i","color=c=0x14213d:s=1080x1920:d=1.6:r=30","-vf",
        f"drawtext=fontfile={F}:text='FOLLOW':fontcolor=0xffd166:fontsize=110:x=(w-text_w)/2:y=700:borderw=5:bordercolor=black,drawtext=fontfile={F}:text='{esc(cta)}':fontcolor=white:fontsize=56:x=(w-text_w)/2:y=880,drawtext=fontfile={F}:text='AI-made guide':fontcolor=0xcccccc:fontsize=44:x=(w-text_w)/2:y=1000",
        "-c:v","libx264","-pix_fmt","yuv420p","-preset","veryfast",o); segs.append(o)
    lst=f"/home/claude/tt/{name}_l.txt"; open(lst,"w").write("".join(f"file {s}\n" for s in segs))
    v=f"/home/claude/tt/{name}_v.mp4"; run("-f","concat","-safe","0","-i",lst,"-c","copy",v)
    d=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",v]))
    out=f"{outdir}/{name}.mp4"; m=pick_music(name)
    run("-i",v,"-ss","10","-i",m,"-map","0:v","-map","1:a","-c:v","libx264","-crf","27","-maxrate","2200k","-bufsize","4000k","-c:a","aac","-b:a","160k","-af",f"afade=t=in:d=0.3,afade=t=out:st={d-1.2:.1f}:d=1.2","-t",f"{d:.2f}",out)
    return out,m
if __name__=="__main__":
    print(build("an08","short08","SEOUL PALACE FEES",[(0.0,2.4),(3.5,1.4),(9.5,1.4),(13.0,1.4),(19.0,1.4),(30.0,1.9)],"seoulbylocals.blogspot.com"))
