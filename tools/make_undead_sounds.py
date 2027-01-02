# Writes the sounds of the undead Oni King, audio/Cue29.wav to Cue39.wav, and his music, audio/Dirge.wav.
# Run: python3 tools/make_undead_sounds.py . from the project folder, with NumPy installed.
import numpy as np, wave, sys
R=sys.argv[1];rng=np.random.default_rng(29);S=32000
def t(d):return np.arange(int(S*d))/S
def filt(x,lo,hi):
    n=len(x);x=np.concatenate([x,np.zeros(S//4)]);F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/S)
    return np.fft.irfft(F/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4),len(x))[:n]
def write(name,x):
    with wave.open(f'{R}/audio/{name}.wav','wb') as o:
        o.setnchannels(1);o.setsampwidth(2);o.setframerate(S);o.writeframes((x*32767).astype('<i2').tobytes())
def save(i,x,peak):
    x=np.tanh(x/np.abs(x).max()*1.4);x-=x.mean();k=int(S*.002);x[:k]*=np.linspace(0,1,k);k=int(S*.04);x[-k:]*=np.linspace(1,0,k);write(f'Cue{i:02d}',x*peak/np.abs(x).max())
def noise(T,lo,hi):x=filt(rng.normal(size=len(T)),lo,hi);return x/np.abs(x).max()
def add(x,s,y):s=int(s*S);n=min(len(y),len(x)-s);x[s:s+n]+=y[:n]
def sweep(f):return 2*np.pi*np.cumsum(f)/S
def drum(d,low,drop,decay,skin):
    T=t(d);p=sweep(low+drop*np.exp(-T*26));return np.sin(p)*np.exp(-T*decay)+.35*np.sin(p*1.59)*np.exp(-T*decay*2)+skin*noise(T,250,2600)*np.exp(-T*55)
def bell(d,f0,parts=((.5,.5,1.1),(1,.5,1.5),(1.19,.35,1.9),(1.5,.25,2.3),(2,.3,2.6),(2.74,.14,3.6),(3.76,.08,5))):
    q=t(d);return sum(a*(np.sin(2*np.pi*f0*f*q)+np.sin(2*np.pi*f0*f*1.004*q))*np.exp(-q*k) for f,a,k in parts)*np.minimum(q/.004,1)
def voices(T,f,wob=.006,breath=.12):       # a choir of ghosts; f is a pitch for every moment
    x=np.zeros(len(T))
    for v in range(4):
        p=sweep(f*2**((v-1.5)*11/1200)*(1+wob*np.sin(2*np.pi*(4.1+.6*v)*T+v*2)))+v
        fm=np.mean(f);x+=sum(np.sin(p*k)*(np.exp(-((fm*k-560)/230)**2)+.5*np.exp(-((fm*k-980)/240)**2)+.08) for k in range(1,8))
    return x/np.abs(x).max()+breath*noise(T,500,3000)
def growl(T,f,hi=900):
    p=sweep(f);x=filt(sum(np.sin(p*k+k*k)/k**.8 for k in range(1,16)),55,hi);return x/np.abs(x).max()*(1+.5*np.sin(2*np.pi*27*T))
# 29 he falls: a blow, armour going down, a bell for the dead
T=t(1.9);x=np.zeros(len(T));add(x,0,1.2*drum(1.2,38,120,4.5,.8));add(x,0,.5*growl(T,95-38*np.minimum(T/.7,1))*np.exp(-T*3.4));add(x,.75,.7*drum(.7,42,80,8,.9))
for k in range(16):
    q=t(.09);f=1100+rng.random()*2200;add(x,.72+.02*k+.03*rng.random(),.16*np.exp(-k*.1)*np.sin(2*np.pi*f*q)*np.exp(-q*55))
add(x,.95,.5*bell(.95,220));save(29,x,.85)
# 30 he rises: ghosts gather for 1.85 s, and then the fire strikes
T=t(3.6);h=1.85;x=np.zeros(len(T));q=t(h);up=(q/h)**2
x[:len(q)]+=up*(.7*voices(q,220*2**(q/h*7/12))+.5*voices(q,311*2**(q/h*6/12))+.4*noise(q,300,1200+0)+.6*growl(q,40+30*q/h,500))
q=t(3.6-h);x[int(h*S):int(h*S)+len(q)]+=1.5*drum(3.6-h,36,150,2.4,1)[:len(q)]+.9*noise(q,120,4200)*np.exp(-q*3.2)+.7*voices(q,330*np.exp(-q*.4))*np.exp(-q*1.9)+.5*bell(3.6-h,110)[:len(q)]
save(30,x,.9)
# 31 his roar, with the dead in it
T=t(1.5);e=np.minimum(T/.06,1)*np.exp(-np.maximum(T-.6,0)*3.4);save(31,(growl(T,72-26*T+5*np.sin(2*np.pi*21*T),1400)+.55*growl(T,146-60*T,2200)+.5*voices(T,392-120*T,.02)+.5*noise(T,200,1800))*e,.9)
# 32 hands out of the graves
T=t(.5);x=.9*drum(.5,58,90,9,.6)
for k in range(13):
    q=t(.05);f=700+rng.random()*1900;add(x,.02+.15*rng.random(),.3*(np.sin(2*np.pi*f*q)+noise(q,900,5000))*np.exp(-q*110))
save(32,x,.62)
# 33 souls cry
T=t(1.2);save(33,(voices(T,440+170*np.sin(np.pi*T/1.2)**2,.018,.3)+.6*voices(T,587+120*np.sin(np.pi*T/1.0),.02,.2))*np.sin(np.pi*np.minimum(T/1.2,1))**.7,.5)
# 34 he vanishes
T=t(.5);save(34,noise(T,400,6000)*np.exp(-((T-.1)/.1)**2)+.6*np.sin(sweep(900*np.exp(-T*7)+90))*np.exp(-T*9)+.3*voices(T,520-500*T)*np.exp(-T*6),.5)
# 35 his blade sends out a wave
T=t(.7);save(35,noise(T,700,7000)*np.exp(-((T-.06)/.06)**2)*1.3+.5*sum(np.sin(2*np.pi*f*T)*np.exp(-T*d) for f,d in((1180,8),(1790,10),(2660,13)))+.9*np.sin(sweep(60+170*np.exp(-T*14)))*np.exp(-T*7)+.3*noise(T,200,1500)*np.exp(-T*5),.7)
# 36 the giant wakes
T=t(2.2);x=np.zeros(len(T));e=np.sin(np.pi*np.minimum(T/2.2,1))**.6;x+=(1.1*growl(T,34+9*np.sin(np.pi*T/2.2),420)+.5*growl(T,68+20*np.sin(np.pi*T/2.2),800)+.4*noise(T,40,260)+.3*voices(T,165+20*T,.02))*e
for k in range(20):
    q=t(.07);add(x,.1+1.6*rng.random(),.22*noise(q,300,2600)*np.exp(-q*70))
save(36,x,.85)
# 37 its hand comes down
T=t(1.);x=1.4*drum(1.,32,130,4.2,1)+.8*noise(T,80,1400)*np.exp(-T*6)
for k in range(14):
    q=t(.06);add(x,.03+.3*rng.random(),.25*noise(q,600,4200)*np.exp(-q*90))
save(37,x,.9)
# 38 its breath
T=t(1.8);e=np.minimum(T/.08,1)*np.minimum((1.8-T)/.5,1);save(38,(noise(T,90,1700)*(1+.4*noise(T,3,14))+.5*noise(T,1500,6500)+.5*growl(T,52+4*np.sin(9*T),600)+.3*voices(T,262+30*np.sin(5*T),.02))*e,.8)
# 39 he is gone for good: a last cry, the souls go up, a bell
T=t(2.9);x=np.zeros(len(T));add(x,0,1.1*drum(1.4,38,130,3.6,.8));x+=.8*growl(T,88*np.exp(-T*.5),1100)*np.exp(-T*2.2)
q=t(2.4);x[int(.4*S):int(.4*S)+len(q)]+=sum(.34*voices(q,f*2**(q/2.4*5/12),.01)*np.sin(np.pi*q/2.4)**1.2 for f in(330,415.3,523.25));add(x,1.,.5*bell(1.9,220));save(39,x,.85)

# ---- the dirge: 16 bars in A minor, 150 beats a minute. Everything that rings past the end is wrapped round to the start.
beat=60/150;bar=4*beat;N=int(round(16*bar*S));mix=np.zeros(N)
def lay(at,y,g=1.):np.add.at(mix,(int(at*S)+np.arange(len(y)))%N,y*g)
note=lambda n:440*2**((n-69)/12)
roots=[45,45,41,40,45,38,41,40]*2;minor=[1,1,0,0,1,1,0,0]*2
def tone(d,f,harm,fall):                    # a plucked or held string of partials
    q=t(d);return sum(a*np.sin(2*np.pi*f*k*q) for k,a in harm)*np.exp(-q*fall)*np.minimum(q/.004,1)*np.minimum((d-q)/.02,1)
saw=[(k,1/k) for k in range(1,11)];reed=[(1,1),(2,.7),(3,.35),(4,.45),(6,.2),(8,.22)];pluck=[(k,1/k**.7) for k in range(1,9)]
big=drum(1.,46,95,5.5,.7);mid=drum(.5,82,70,10,.8);rim=noise(t(.06),900,5200)*np.exp(-t(.06)*80)
for b in range(16):
    at=b*bar;r=roots[b];third=3 if minor[b] else 4
    for k,g in((0,1.),(3,.55),(4,.8),(6,.5),(8,.95),(11,.55),(12,.8),(14,.6)):lay(at+k*beat/4,big if g>.7 else mid,.62*g)
    for k in(2,5,7,10,13,15):lay(at+k*beat/4,rim,.1)
    if b%4==3:
        for k in range(8):lay(at+(8+k)*beat/4,mid,.2+.05*k)
    for k in range(16):                    # a galloping bass
        if k%4!=1:lay(at+k*beat/4,filt(tone(beat/4*.95,note(r-12),saw,7),30,620),.26)
    chord=[r+12,r+12+third,r+19,r+24];q=t(bar)
    for n in chord:                        # organ, with the ghosts above it in the second half
        lay(at,tone(bar,note(n),reed,0)*(.85+.15*np.sin(2*np.pi*5.6*q)),.042)
    if b>=8:
        for n in chord[1:]:lay(at,voices(q,np.full(len(q),note(n+12)))*np.sin(np.pi*q/bar)**.5,.075)
    arp=[0,third,7,12,7,third,12,third+12]  # a harpsichord runs over the chord
    for k in range(16):lay(at+k*beat/4,tone(.34,note(r+24+arp[(k*(1 if b%2 else 3))%8]),pluck,11),.05+.02*(k%4==0))
    if b%8==0:lay(at,bell(3.2,note(57)),.17)
tune=[(0,4,76),(4,2,77),(6,2,76),(8,3,72),(11,1,74),(12,4,71),(16,3,69),(19,1,72),(20,3,77),(23,1,76),(24,4,72),(28,2,71),(30,2,68)]
for k in(0,1):                              # the melody, first low and hollow, then an octave up
    for s,d,n in tune:
        q=t(d*beat+.12);f=note(n-12+12*k)*(1-.035*np.exp(-q*22))*(1+.007*np.sin(2*np.pi*5.4*q)*np.minimum(q/.3,1));p=sweep(f)
        y=(np.sin(p)+.45*np.sin(2*p)+.3*np.sin(3*p)+.12*np.sin(5*p)+.16*noise(q,900,4000))*np.minimum(q/.03,1)*np.minimum((q[-1]-q)/.1,1);lay(k*32*beat+s*beat,y,.12)
echo=np.zeros(N)
for d,g in((.113,.2),(.197,.16),(.3,.13),(.6,.1)):echo+=g*np.roll(mix,int(d*S))
mix+=echo;mix=np.tanh(mix/mix.std()*.26);mix*=.155/mix.std();assert np.abs(mix).max()<1;write('Dirge',mix)
