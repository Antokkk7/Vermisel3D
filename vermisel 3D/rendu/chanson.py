"""Les sons du local de sport, entierement synthetises (aucun enregistrement).  python chanson.py JEU
Pour mettre un autre morceau : remplacer JEU/Sounds/uiia.wav (la danse dure 12,5 s, a 150 battements par minute) ou oia.wav, en WAV ou en OGG renomme dans construire.py"""
import numpy as np, wave, sys
sr=44100; rg=np.random.default_rng(5)
VOY={'u':(330,820,2500,3500),'i':(300,2450,3100,3900),'a':(880,1500,2800,3900),'o':(480,900,2600,3600)}
def voix(syl,f0,dur,niv=1.0):
    """chat chanteur : source glottique + formants qui glissent d'une voyelle a l'autre.  syl : [(voyelle, duree relative)]"""
    n=int(sr*dur); t=np.arange(n)/sr; tot=sum(d for _,d in syl); c=np.cumsum([0]+[d/tot for _,d in syl]); x=t/dur
    P=[]; V=[]
    for (v,_),a,b in zip(syl,c,c[1:]): m=min(.03/dur,(b-a)*.3); P+= [a+m,b-m]; V+=[VOY[v]]*2
    F=[np.interp(x,P,[q[k] for q in V]) for k in range(4)]; f=np.interp(x,np.linspace(0,1,len(f0)),f0)*(1+.012*np.sin(2*np.pi*6.5*t)); ph=np.cumsum(f)/sr
    out=np.zeros(n); G=(1,.75,.42,.22); B=(90,120,180,260)
    for h in range(1,60):   # somme d'harmoniques, chacune pesee par les formants
        fh=f*h; ok=fh<9000; w=sum(g/(1+((fh-Fk)/b)**2) for g,Fk,b in zip(G,F,B))+.012; out+=np.where(ok,w*np.sin(2*np.pi*h*ph+h*h*.3)/h**.35,0)
    env=np.clip(t*90,0,1)*np.clip((dur-t)*45,0,1)
    for a in c[1:-1]: env*=1-.35*np.exp(-((x-a)*dur/.010)**2)   # petite attaque a chaque syllabe
    out=out*env+rg.normal(0,.02,n)*env; return niv*out/np.abs(out).max()
def pose(b,s,t0,g=1.0): i=int(t0*sr); m=min(len(s),len(b)-i); b[i:i+m]+=g*s[:m]
def filtre(x,bas,haut): f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/sr); f*=1/(1+(q/haut)**4)*(1-1/(1+(q/max(bas,1))**4)); return np.fft.irfft(f,len(x))
def wav(p,a,v=.8):
    a=np.atleast_2d(a.T).T; a=a/np.abs(a).max()*v; w=wave.open(p,'wb'); w.setnchannels(a.shape[1]); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a*32767).astype('<i2').tobytes()); w.close()
def oia(): return np.concatenate([voix([('o',1),('i',1),('a',1.6)],(392,440,523,494,440),.72),np.zeros(int(sr*.1))])
def note(m): return 440*2**((m-69)/12)
def uiia():
    T=.1; N=128; b=np.zeros(int(sr*(N*T+1.2))); vx=b.copy(); mus=b.copy(); kick=b.copy()
    P=[['u','i','i','a',' ','u','i','i','a',' ','u','i','a',' ','u','a'],['o','i','i','a','i','o','o',' ','o','i','i','a','i','o','i','a']]   # 16 syllabes = 1,6 s
    mel=[76,76,79,76,76,79,81,79,76,76,74,72,72,74,76,72]
    for m in range(8):
        p=P[m%2]; i=0
        while i<16:
            if p[i]==' ': i+=1; continue
            j=i
            while j<16 and p[j]!=' ' and j-i<4: j+=1
            f=[]; [f.extend((note(mel[k]-(0 if m<6 else -2 if m==6 else 0)),)*2) for k in range(i,j)]; pose(vx,voix([(p[k],1) for k in range(i,j)],f,(j-i)*T+.02),(m*16+i)*T,1.0); i=j
    t=np.arange(int(sr*.30))/sr; k_=np.sin(2*np.pi*(48*t+70*(1-np.exp(-t*32))/32*2.2))*np.exp(-t*11)+.4*rg.normal(0,1,len(t))*np.exp(-t*400); t2=np.arange(int(sr*.09))/sr; hat=filtre(rg.normal(0,1,len(t2)),6500,16000)*np.exp(-t2*55); t3=np.arange(int(sr*.2))/sr; cl=filtre(rg.normal(0,1,len(t3)),900,6500)*np.exp(-t3*24)
    ac=[(57,60,64),(53,57,60),(48,52,55),(55,59,62)]
    for s in range(8,N):
        t0=s*T; fin=s>=112
        if s%4==0 and not (fin and s>=120): pose(kick,k_,t0,1.0)
        if fin and s%(2 if s<118 else 1)==0: pose(kick,cl,t0,.25+.05*(s-112))
        if s%4==2: pose(mus,hat,t0,.5)
        if s%8==4 and s>=32: pose(mus,cl,t0,.45)
        a=ac[(s//16)%4]; n=int(sr*T*1.0); q=np.arange(n)/sr; e=np.exp(-q*9)*np.clip(q*300,0,1); d=.35+.65*((s%4)/3)   # pompe sur la grosse caisse
        saw=lambda f:2*((f*q)%1)-1; r=note(a[0]-24); bs=np.tanh(2.2*(saw(r)+.6*np.sin(2*np.pi*r*q)))*e*(s%4!=0); pose(mus,filtre(bs,30,900),t0,.55)
        if s>=32: ch=sum(saw(note(x+12)*u)+0 for x in a for u in (.994,1.0,1.006)); pose(mus,filtre(ch*np.exp(-q*5)*np.clip(q*300,0,1),250,6000),t0,.11*d)
        if s>=64: lead=np.sign(np.sin(2*np.pi*note(mel[s%16])*q))*np.exp(-q*14); pose(mus,filtre(lead,300,5000),t0,.10)
    t=np.arange(int(sr*1.6))/sr; ris=filtre(rg.normal(0,1,len(t)),1500,9000)*(t/1.6)**2; pose(mus,ris,11.2,.35)
    ech=np.zeros_like(vx); [pose(ech,vx,k*.3,.22/k) for k in (1,2)]; vx[int(12.4*sr):]*=0; g=np.tanh(1.15*(.95*vx+.55*ech+.9*mus+1.0*kick)); dr=np.roll(g,int(.009*sr)); return np.stack([.85*g+.15*dr+.1*ech,.85*g+.15*dr-.1*ech],1)
def coupure():   # le courant saute, puis un coeur qui bat, de plus en plus vite
    t=np.arange(int(sr*5.6))/sr; m=np.exp(-t*2.2); b=.5*np.sign(np.sin(2*np.pi*np.cumsum(30+90*np.exp(-t*2.6))/sr))*m; b=filtre(b,30,1200)+.7*filtre(np.exp(-t*60)*rg.normal(0,1,len(t)),200,6000); c=1.5
    while c<5.4:
        for d,g in ((0,1),(.17,.7)): q=np.arange(int(sr*.25))/sr; pose(b,np.sin(2*np.pi*(52*q+9*(1-np.exp(-q*30))/3))*np.exp(-q*17)*np.clip(q*200,0,1),c+d,.55*g)
        c+=.85-.09*(c-1.5)
    return b*np.clip((5.6-t)*8,0,1)
def choc():   # a travers le mur : gros coup, briques qui tombent, et le chat au loin
    n=int(sr*2.6); t=np.arange(n)/sr; b=1.2*np.exp(-t*5)*np.sin(2*np.pi*(44*t+3*(1-np.exp(-t*18))))+.9*filtre(rg.normal(0,1,n),70,4200)*np.exp(-t*7)
    for k in range(26): u=.18+1.7*rg.random()**1.6; q=np.arange(int(sr*.09))/sr; pose(b,filtre(rg.normal(0,1,len(q)),300+500*rg.random(),2500+2500*rg.random())*np.exp(-q*55),u,.6*(1-u/2.4))
    pose(b,filtre(voix([('o',1),('i',1),('a',1.6)],(392,440,523,494,440),.6),300,2600),1.75,.10); return b
if __name__=='__main__':
    D=sys.argv[1]+'/Sounds'; wav(D+'/oia.wav',oia(),.7); wav(D+'/uiia.wav',uiia(),.85); wav(D+'/coupure.wav',coupure(),.6); wav(D+'/choc.wav',choc(),.85); print('sons ok')
