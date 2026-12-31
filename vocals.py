"""Sings the lyrics in scene.html: espeak-ng speech, vocoded onto the melody.
Writes vocals.wav and timings.json (when each word starts, for the on-screen text)."""
import json, re, subprocess, wave, io
import numpy as np
SR=44100; BAR=2.5; NF=1024; HOP=256; WIN=np.hanning(NF+1)[:-1]
MELODY={2:[69,71,73,74,73,71],3:[71,69,66,69,66,64],4:[67,69,71,74,71,69],5:[69,71,73,71,69,64],
 7:[78,None,76,74,None,None],8:[76,74,73,71,69,None],9:[78,None,81,79,None,None],10:[76,74,73,71,73,74],
 12:[69,71,73,74,73,71],13:[71,74,73,71,69,66],14:[78,None,76,74,None,None],15:[79,78,76,74,76,78],
 17:[81,None,78,76,74,None],18:[76,78,79,78,76,74],19:[74]}
def say(text,speed):
    raw=subprocess.run(['espeak-ng','-v','en-us+f3','-p','50','-s',str(speed),'--stdout',text],capture_output=True,check=True).stdout
    w=wave.open(io.BytesIO(raw)); r=w.getframerate(); v=np.frombuffer(raw[44:],np.int16)/32768
    v=np.interp(np.arange(0,len(v),r/SR),np.arange(len(v)),v)
    on=np.flatnonzero(abs(v)>.01); return v[on[0]:on[-1]+1]
def sing(bar,text,rng):
    target=2.2; speed=170
    for _ in range(4):
        v=say(text,speed); speed=int(np.clip(speed*len(v)/SR/target,90,230))
    v=say(text,speed); natural=len(v)/SR; words=text.split(' ')
    # a word starts where the rest of the line, spoken alone, would have to begin
    starts=[0]
    for i in range(1,len(words)): starts.append(max(starts[-1]+.08,natural-len(say(' '.join(words[i:]),speed))/SR))
    dur=min(target,natural*1.6); k=dur/natural
    # speech envelope, stretched to fit
    p=np.pad(v,NF); S=np.array([abs(np.fft.rfft(p[i:i+NF]*WIN)) for i in range(0,len(p)-NF,HOP)])
    n=int(len(S)*k); pos=np.linspace(0,len(S)-1,n); lo=pos.astype(int); hi=np.minimum(lo+1,len(S)-1); fr=(pos-lo)[:,None]
    S=S[lo]*(1-fr)+S[hi]*fr
    ker=np.hanning(11); ker/=ker.sum(); E=np.array([np.convolve(s,ker,'same') for s in S])
    freq=np.fft.rfftfreq(NF,1/SR); hiss=(E[:,freq>3500]**2).sum(1)/((E**2).sum(1)+1e-9); un=np.clip((hiss-.25)/.3,0,1)
    # carrier: glide between melody notes, one octave down, with late vibrato
    N=n*HOP+NF; t=np.arange(N)/SR; notes=[]; last=None
    for m in MELODY[bar]:
        last=m if m else last; notes.append(last-12)
    midi=np.array(notes)[np.minimum((t*len(notes)/BAR).astype(int),len(notes)-1)].astype(float)
    g=int(.05*SR); midi=np.convolve(np.pad(midi,(g,g),'edge'),np.ones(g)/g,'same')[g:-g]+.18*np.sin(2*np.pi*5.3*t)
    car=np.zeros(N)
    for det in(-.07,0,.07):
        f0=440*2**((midi+det-69)/12); ph=2*np.pi*np.cumsum(f0)/SR
        for h in range(1,31): car+=np.cos(h*ph+h*h*.3+det*9)*(h*f0<16000)
    car/=car.std(); noi=rng.standard_normal(N); out=np.zeros(N)
    for i in range(n):
        a=i*HOP; C=np.fft.rfft(car[a:a+NF]*WIN)*(1-un[i])+np.fft.rfft(noi[a:a+NF]*WIN)*(.12+.8*un[i])
        out[a:a+NF]+=np.fft.irfft(C*E[i]*(1+freq/5000))*WIN
    out=out[NF//2:]; out/=np.sqrt((out**2).mean()); out=np.tanh(out*.5)
    fade=int(.03*SR); out[-fade:]*=np.linspace(1,0,fade)
    return out,[round(s*k,3) for s in starts],dur
def main():
    html=open('scene.html',encoding='utf8').read(); block=re.search(r'const LY=\{(.*?)\};',html,re.S).group(1)
    lyrics={int(a):b.lstrip('*') for a,b in re.findall(r'(\d+):"([^"]*)"',block)}
    mix=np.zeros(50*SR); times={}; rng=np.random.default_rng(7)
    for bar,text in lyrics.items():
        s,times[bar],d=sing(bar,text,rng); i=int(bar*BAR*SR); mix[i:i+len(s)]+=s
        print(bar,text,'| %.2fs'%d,times[bar])
    mix/=abs(mix).max()
    w=wave.open('vocals.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32000).astype(np.int16).tobytes())
    json.dump(times,open('timings.json','w'))
if __name__=='__main__': main()
