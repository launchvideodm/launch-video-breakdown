"""Decode a local film. Output frame-indexed evidence, never semantic guesses."""
import argparse, csv, json, subprocess, wave
from pathlib import Path
import cv2 as cv
import numpy as np

def dump(p, v):
    p.write_text(json.dumps(v, ensure_ascii=False, indent=2), encoding="utf8")

def probe(src):
    cmd=['ffprobe','-v','error','-select_streams','v:0','-show_frames',
         '-show_entries','frame=best_effort_timestamp_time,pkt_duration_time,duration_time','-of','json',str(src)]
    frames=json.loads(subprocess.check_output(cmd))['frames']
    a=np.array([float(f['best_effort_timestamp_time']) for f in frames])
    a-=a[0]
    if len(a)<2 or np.any(np.diff(a)<=0): raise ValueError("Need at least two increasing timestamps. Normalize a working copy first.")
    last=float(frames[-1].get('duration_time') or frames[-1].get('pkt_duration_time') or np.median(np.diff(a)))
    return np.round(np.r_[a,a[-1]+last],6)

def film(src):
    v=cv.VideoCapture(str(src))
    if not v.isOpened(): raise ValueError('Cannot decode '+str(src))
    return v

def audio(src,d):
    path=d/'listen.wav'
    r=subprocess.run(['ffmpeg','-v','error','-y','-i',str(src),'-map','0:a:0?','-vn','-ac','1','-ar','16000',str(path)],capture_output=True)
    if r.returncode:
        return {'status':'No audio decoded','reason':r.stderr.decode(errors='replace')[:250]}
    with wave.open(str(path),'rb') as w:
        a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
    if len(a)<320:return {'status':'Audio too short'}
    x=a[:len(a)//320*320].reshape(-1,320)
    rms=np.sqrt((x*x).mean(axis=1))
    spec=np.abs(np.fft.rfft(x*np.hanning(320),axis=1))
    flux=np.maximum(0,np.diff(np.log1p(spec),axis=0)).mean(axis=1)
    peaks=[];threshold=max(.015,np.percentile(flux,96)) if flux.size else 1
    for i in np.argsort(-flux):
        if flux[i]<threshold:break
        if all(abs(i-j)>7 for j in peaks):peaks.append(int(i))
    return {'status':'decoded','peak_dbfs':round(float(20*np.log10(max(1e-6,np.max(abs(a))))),1),
            'onsets_s':[round((i+1)*.02,2) for i in sorted(peaks)],
            'envelope':[round(float(np.max(rms[i:i+5])),4) for i in range(0,len(rms),5)]}

def sheets(src,d,ids,label,width=240,cols=5,rows=7):
    v=film(src);ids=set(ids)
    w,h=int(v.get(3)),int(v.get(4))
    height=round(width*h/w)
    if height>width: cols=min(cols,4);rows=3
    page=None;count=0
    for i in range(max(ids)+1):
        if not v.grab(): raise RuntimeError(f'Decode stopped at {i}')
        if i not in ids:continue
        ok,f=v.retrieve()
        if not ok: raise RuntimeError(i)
        if label=='still':
            cv.imwrite(str(d/f'f{i}.jpg'),f,[cv.IMWRITE_JPEG_QUALITY,96]);continue
        size=cols*rows
        pos=count%size
        if not pos:page=np.full(((height+23)*rows,width*cols,3),25,np.uint8)
        y,x=pos//cols*(height+23),pos%cols*width
        page[y:y+height,x:x+width]=cv.resize(f,(width,height),interpolation=cv.INTER_AREA)
        cv.putText(page,str(i),(x+5,y+height+16),0,.48,(225,225,225),1,cv.LINE_AA)
        count+=1
        if count%size==0 or count==len(ids):
            cv.imwrite(str(d/f'{label}-{(count-1)//size+1:03}.jpg'),page[:y+height+23])
    v.release()

def scan(src,d,hz):
    t=probe(src);v=film(src);score=[];prev=None
    while True:
        ok,f=v.read()
        if not ok:break
        small=cv.resize(f,(192,108),interpolation=cv.INTER_AREA)
        hsv=cv.cvtColor(small,cv.COLOR_BGR2HSV)
        if prev is None:score.append(0.)
        else:
            delta=cv.absdiff(hsv,prev)
            score.append(float(np.mean(cv.mean(delta)[:3])))
        prev=hsv
    if len(t)!=len(score)+1:raise ValueError('Video timestamp count differs from decoded frames')
    n=len(score)
    meta=dict(source=str(src),frames=n,width=int(v.get(3)),height=int(v.get(4)),
              fps=round(v.get(5),5),duration=float(t[-1]),audio=audio(src,d))
    v.release()
    cand=[]
    for i,x in enumerate(score):
        if i==0:continue
        near=score[max(0,i-3):i]+score[i+1:i+4]
        base=max(0.4,float(np.mean(near)))
        # A small white wordmark on black can occupy less than 1% of the frame.
        isolated=x>=1 and max(near)<x/3
        if isolated or (x>=8 and x/base>=2.6) or (x>=26 and x>=max(near)) or (x>=3 and x/base>=5):
            cand.append(i)
    dump(d/'film.json',meta);dump(d/'times.json',t.tolist())
    with (d/'changes.csv').open('w',newline='') as f:
        out=csv.writer(f);out.writerow(['frame','seconds','change','candidate'])
        for i,x in enumerate(score):out.writerow([i,t[i],round(x,3),int(i in cand)])
    starts=[0]+cand
    dump(d/'candidates.json',starts)
    sample=set(np.clip(np.searchsorted(t,np.arange(0,t[-1],1/hz)),0,n-1))|{n-1}
    sample.update((a+b-1)//2 for a,b in zip(starts,starts[1:]+[n]))
    sheets(src,d,sample,'scan')
    if cand:sheets(src,d,[j for i in cand for j in (i-1,i)],'pairs',200,6,8)
    print(src.name,n,round(t[-1],3),meta['audio']['status'],len(cand),'candidate boundaries', [round(t[i],2) for i in cand[:70]])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--hz',type=float,default=3)
    p.add_argument('--detail',help='frames, comma separated or inclusive a:b[:step]')
    a=p.parse_args();src=a.source.resolve();d=a.out
    if a.detail:
        meta=json.loads((d/'film.json').read_text())
        if Path(meta['source'])!=src:raise ValueError('Wrong source')
        ids=set()
        for token in a.detail.split(','):
            i,*end=map(int,token.split(':'))
            ids.update(range(i,end[0]+1,end[1] if len(end)>1 else 1) if end else [i])
        if not ids or min(ids)<0 or max(ids)>=meta['frames']:raise ValueError('Invalid frame range')
        if len(ids)<7:sheets(src,d,ids,'still')
        else:sheets(src,d,ids,'detail',360,4,5)
    else:
        if not 0<a.hz<=120:raise ValueError('Choose sampling rate in (0,120]')
        if d.exists() and any(d.iterdir()):raise FileExistsError('Choose an empty review folder')
        d.mkdir(parents=True,exist_ok=True);scan(src,d,a.hz)
