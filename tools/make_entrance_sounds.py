# Writes the sounds of the Oni King's entrance, audio/Cue16.wav to Cue19.wav. The tonal parts are in A minor, like audio/Chase.wav.
# Run: python3 tools/make_entrance_sounds.py . from the project folder, with NumPy installed.
import numpy as np, wave, sys
R=sys.argv[1]; rng=np.random.default_rng(16)
S=32000
def t(d):return np.arange(int(S*d))/S
def filt(x,lo,hi):                                                     # padded, so a tail never wraps round to the start
    n=len(x);x=np.concatenate([x,np.zeros(S//4)])
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/S);F*=1/(1+(lo/np.maximum(f,1))**4)*1/(1+(f/hi)**4);return np.fft.irfft(F,len(x))[:n]
def save(i,x,peak):
    x=np.tanh(x/np.abs(x).max()*1.4);x-=x.mean();k=int(S*.002);x[:k]*=np.linspace(0,1,k);k=int(S*.03);x[-k:]*=np.linspace(1,0,k);x*=peak/np.abs(x).max()
    with wave.open(f'{R}/audio/Cue{i:02d}.wav','wb') as o:
        o.setnchannels(1);o.setsampwidth(2);o.setframerate(S);o.writeframes((x*32767).astype('<i2').tobytes())
def noise(T,lo,hi):x=filt(rng.normal(size=len(T)),lo,hi);return x/np.abs(x).max()
def add(x,s,y):s=int(s*S);n=min(len(y),len(x)-s);x[s:s+n]+=y[:n]
def drum(d,low,drop,decay,skin):                                       # a taiko: falling pitch, the skin's overtones, the stick
    T=t(d);p=2*np.pi*np.cumsum(low+drop*np.exp(-T*26))/S
    return np.sin(p)*np.exp(-T*decay)+.35*np.sin(p*1.59)*np.exp(-T*decay*2)+.2*np.sin(p*2.3)*np.exp(-T*decay*3)+skin*noise(T,250,2600)*np.exp(-T*55)
A=55.                                                                  # A1, the key note

T=t(.7);x=drum(.7,41,105,6.5,.55)                                      # Stomp: thud and sub drop
x+=.6*noise(T,350,2400)*np.minimum(T/.02,1)*np.exp(-T*11)*(.35+.65*(np.abs(noise(T,8,45))))  # ground under the sole
for k in range(26):                                                    # gravel thrown up
    q=t(.03);add(x,.03+.36*rng.random()**1.5,(.1+.2*rng.random())*noise(q,900,4200)*np.exp(-q*170))
for k in range(9):                                                     # lacquered plates knocking together
    q=t(.06);f=1250+rng.random()*1500;add(x,.06+.032*k+.014*rng.random(),.12*np.exp(-k*.16)*(np.sin(2*np.pi*f*q)+.6*np.sin(2*np.pi*f*1.73*q))*np.exp(-q*75))
save(16,x,.64)

T=t(4);x=np.zeros(len(T))                                              # Omen: nothing of weight below 130 Hz, where the stomps land
sw=np.sin(np.pi/2*np.minimum(T/2.3,1))**2*np.where(T>2.5,np.cos(np.pi/2*np.clip((T-2.5)/1.5,0,1))**2,1)
for d in(-.35,0,.4):                                                   # overtones of a low A, heard as that A without sounding it
    for k in range(3,13):x+=.42/k*np.sin(2*np.pi*(A*k+d*k/3)*T+rng.random()*6.28)*(1+.25*np.sin(2*np.pi*(.3+.07*k)*T+k))
pad=np.zeros(len(T))
for f,a in((220,1),(261.63,.8),(329.63,.8),(440,.5),(466.16,.16)):     # a choir on A, C and E, with a faint sour B flat
    for v in range(5):
        p=2*np.pi*np.cumsum(f*2**((v-2)*9/1200)*(1+.004*np.sin(2*np.pi*(4.3+.35*v)*T+v*2)))/S+rng.random()*6.28
        pad+=a*sum(np.sin(p*k)*(np.exp(-((f*k-620)/260)**2)+.55*np.exp(-((f*k-1080)/240)**2)+.12) for k in range(1,7))
x=x/np.abs(x).max()*.95+pad/np.abs(pad).max()*.42+.1*noise(T,300,1500);x*=sw
for s,g in((.55,1),(2.15,.6)):                                         # the temple bell, far off: struck twice, dulled, beating
    q=t(4-s);b=sum(a*(np.sin(2*np.pi*f*q)+np.sin(2*np.pi*(f+.9)*q))*np.exp(-q*d) for f,a,d in((220,.5,.9),(440,.35,1.3),(523.25,.25,1.7),(659.26,.22,2.1),(1187,.1,3.5),(1661,.05,5)))
    add(x,s,.17*g*b*np.minimum(q/.006,1)*np.minimum((4-s-q)/.9,1))
x=filt(filt(x,135,3800),110,6000)
save(17,x,.5)

T=t(.9);h=.3;x=np.zeros(len(T))                                        # Eyes: drawn in backwards, then the sting at .3 s
q=t(h);r=np.exp(-(h-q)*13)*np.minimum(q/.05,1)*np.minimum((h-q)/.004,1)
x[:len(q)]+=r*(.5*noise(q,900,6500)+.3*sum(np.sin(2*np.pi*f*q) for f in(880,1318.5,1760)))
q=t(.9-h);sting=sum(a*(np.sin(2*np.pi*f*q)+.6*np.sin(2*np.pi*f*1.004*q+1))*np.exp(-q*d) for f,a,d in((1760,.3,5),(2637,.3,6),(3729,.2,7.5),(4978,.17,9),(6645,.1,13)))
add(x,h,(.62*sting+.35*noise(q,2500,9000)*np.exp(-q*70))*np.minimum(q/.0015,1))
add(x,h,1.05*drum(.9-h,A,70,7,.2)+.22*np.sin(2*np.pi*2*A*q)*np.exp(-q*6))
save(18,x,.7)

T=t(1.8);x=np.zeros(len(T))                                            # NameSlam: one kanji, the next, then the whole name
add(x,0,.72*drum(.6,62,120,9,.9));add(x,.22,.8*drum(.6,A,120,9,.95))
q=t(1.3);add(x,.5,1.25*drum(1.3,A*.75,135,3.6,.7)+.5*noise(q,90,900)*np.exp(-q*14))
gong=sum(a*np.sin(2*np.pi*f*q*(1+.0015*np.exp(-q*3))+i*1.7)*np.exp(-q*d)*(1-.8*np.exp(-q*b)) for i,(f,a,d,b) in enumerate((
    (110,.5,1.6,40),(164.8,.4,1.7,40),(221.5,.42,1.8,30),(277,.16,2.2,20),(331,.34,2.1,16),(443,.26,2.4,12),(587,.22,2.7,10),(761,.18,3,8),(1043,.15,3.4,7),(1396,.12,3.9,7),(1873,.09,4.6,6))))
add(x,.5,.95*gong+.3*noise(q,1500,6000)*np.minimum(q/.05,1)*np.exp(-q*5))
g=np.zeros(len(q))                                                     # brass and throat: low A and E, rasped
for f,a in((A,1),(A*1.5,.5),(A*2,.6)):
    p=2*np.pi*np.cumsum(f*(1-.05*np.exp(-q*14)+.006*np.sin(2*np.pi*5.5*q)))/S;g+=a*sum(np.sin(p*k+k*k)/k**.8 for k in range(1,15))
g=filt(g,70,750)*(1+.45*np.sin(2*np.pi*27.5*q));add(x,.5,.6*g/np.abs(g).max()*np.minimum(q/.06,1)*np.exp(-np.maximum(q-.25,0)*3.2))
x*=np.minimum((1.8-T)/.5,1)
save(19,x,.9)
