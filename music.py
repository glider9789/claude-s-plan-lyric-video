import numpy as np, wave
from vocals import MELODY
SR=44100; B=.625; BAR=2.5; N=int(SR*51); L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(4)
send=np.zeros(N)
f=lambda m:440*2**((m-69)/12)
def add(t,s,g=1,pan=0,rv=0):
    i=int(t*SR); s=s[:max(0,N-i)]
    L[i:i+len(s)]+=s*g*(1-max(0,pan)); R[i:i+len(s)]+=s*g*(1+min(0,pan)); send[i:i+len(s)]+=s*g*rv
def env(n,a,r):
    e=np.ones(n);a=int(a*SR);r=min(int(r*SR),n-a);e[:a]=np.linspace(0,1,a);e[n-r:]*=np.linspace(1,0,r)**2;return e
def tone(m,d,h,a=.01,r=.2,vib=0,det=0):
    n=int(d*SR);t=np.arange(n)/SR;s=np.zeros(n)
    for k,g in enumerate(h,1):
        s+=g*np.sin(2*np.pi*f(m)*(1+det)*k*t+vib*k*np.sin(2*np.pi*5.2*t))
    return s*env(n,a,r)
def pluck(m,d=.5):
    n=int(d*SR);t=np.arange(n)/SR
    return sum(np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*(5+4*k))/k for k in range(1,6))*env(n,.003,.05)
ch=[[50,57,61,64,66],[47,54,57,62,66],[43,55,59,62,66],[45,57,59,64,69]]
intense=lambda b:b in(7,8,9,10,14,15,17,18)
def kick():
    t=np.arange(int(.35*SR))/SR;return np.sin(2*np.pi*(48*t+4*(1-np.exp(-t*28))))*np.exp(-t*9)
def noise(d,k):
    n=int(d*SR);x=np.diff(rng.standard_normal(n),prepend=0);return x*np.exp(-np.arange(n)/SR*k)
for b in range(20):
    c=ch[b%4] if b<19 else ch[0]; T=b*BAR; big=intense(b)
    for m in c[1:]:
        for det,p in((-.002,-.5),(.002,.5)):
            add(T,tone(m,BAR+.5,[1,.35,.18,.08],.35,.7,det=det),.035 if big else .028,p,.4)
    for e in range(8):
        if 1<=b<19: add(T+e*B/2,pluck(c[1+[0,2,1,3,2,3,1,2][e]]+12),.085 if big else .055,(-.4,.4)[e%2],.5)
    if 2<=b<19:
        for q in((0,1.5,2,3.5) if big else (0,2.5)): add(T+q*B,tone(c[0]-12,B*.9,[1,.5,.25,.1],.008,.12),.2)
        for q in((0,1,2,3) if big else(0,2)): add(T+q*B,kick(),.42)
        for q in(1,3): add(T+q*B,noise(.22,20),.09,0,.4)
        for e in range(8): add(T+e*B/2,noise(.05,90),.05 if e%2 else .025,.3)
    if b==19: add(T,pluck(74,2.4),.15,0,.8)
mel=MELODY
for b,ms in mel.items():
    for i,m in enumerate(ms):
        if m:
            hold=1.1 if i+1<len(ms) and ms[i+1] is None else .62
            if b==19: hold=2.2
            add(b*BAR+i*B*4/6,tone(m,hold*.8,[1,.2,.3,.06,.1],.025,.2,vib=.1),.085 if b==19 else .022,.1,.6)
w=wave.open('voice.wav');sr=w.getframerate();v=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
v=np.interp(np.arange(0,len(v),sr/SR),np.arange(len(v)),v);v/=abs(v).max()
D=np.ones(N)
for b in(6,11,16):
    i=int((b*BAR+.6)*SR);D[i:i+len(v)]=.4
D=np.convolve(D,np.ones(4000)/4000,'same'); D[:4000]=1; D[-4000:]=1
w=wave.open('vocals.wav');vo=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768
act=np.convolve(abs(vo),np.ones(4410)/4410,'same');duck=1-.35*np.clip(act/.1,0,1)
L[:len(vo)]*=duck;R[:len(vo)]*=duck
band=np.sqrt((L[:len(vo)][act>.02]**2).mean());vg=1.25*band/np.sqrt((vo[act>.02]**2).mean());print('vocal gain',vg)
L*=D;R*=D;send*=D
add(0,vo,vg,0,.3)
for b in(6,11,16):
    add(b*BAR+.6,v,.6,0,.25)
    for k,m in enumerate((81,86)): add(b*BAR+.2+k*.12,pluck(m),.12,0,.5)
def ir(s):
    n=int(1.8*SR);g=np.random.default_rng(s).standard_normal(n)*np.exp(-np.arange(n)/SR*3.2);return np.convolve(g,np.ones(6)/6,'same')
def conv(x,h):
    M=2**int(np.ceil(np.log2(len(x)+len(h))));return np.fft.irfft(np.fft.rfft(x,M)*np.fft.rfft(h,M),M)[:len(x)]
L+=conv(send,ir(1))*.035;R+=conv(send,ir(2))*.035
o=np.stack([L,R],1)[:50*SR];o[-SR:]*=np.linspace(1,0,SR)[:,None];o=np.tanh(o/abs(o).max()*1.5)*.88
w=wave.open('song.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype(np.int16).tobytes())
print('voice',len(v)/SR,'rms per 5s',[round(float(o[i*5*SR:(i+1)*5*SR].std()),3) for i in range(10)])
