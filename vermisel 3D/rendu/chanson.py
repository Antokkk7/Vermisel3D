"""Les sons du local de sport, entierement synthetises (aucun enregistrement).  python chanson.py JEU
La danse du chat est une composition originale.  Pour mettre un autre morceau : remplacer JEU/Sounds/uiia.wav (12,4 s, 148,5 battements par minute, voir uiia() pour les moments forts)"""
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
def oia(): return np.concatenate([voix([('o',1),('i',1),('a',1.6)],(392,440,523,494,440),.72),np.zeros(int(sr*1.1))])   # le moteur repete le son d'une animation : le silence couvre la fin du tour
def note(m): return 440*2**((m-69)/12)
def dent(f,n,ph=0.):
    """dent de scie sans repliement ; f : frequence (nombre ou tableau de n valeurs)"""
    dt=np.broadcast_to(np.asarray(f,float)/sr,(n,)); t=(ph+np.cumsum(dt)-dt)%1; y=2*t-1; a=t<dt; y=y-np.where(a,2*t/dt-(t/dt)**2-1,0); a=t>1-dt; u=(t-1)/dt; return y-np.where(a,u*u+2*u+1,0)
def nappe(m,n,ecart=.011,k=7):
    """supersaw stereo : k dents de scie un peu desaccordees, ecartees a gauche et a droite"""
    o=np.zeros((n,2))
    for i,d in enumerate(np.linspace(-1,1,k)): o+=dent(note(m)*(1+ecart*d),n,(i*.37+m*.13)%1)[:,None]*np.array([.5-.42*d,.5+.42*d])*(1 if i==k//2 else .8)
    return o/k**.5
def filtre2(x,bas,haut): return np.stack([filtre(x[:,c],bas,haut) for c in (0,1)],1)
def salle(x,duree,haut=7000):
    """reverberation : une salle de fete"""
    n=int(sr*duree); t=np.arange(n)/sr; r=np.stack([filtre(rg.normal(0,1,n)*np.exp(-t*5/duree),250,haut) for _ in (0,1)],1); r/=np.sqrt((r**2).sum(0)); m=len(x)+n; return np.fft.irfft(np.fft.rfft(x,m,0)*np.fft.rfft(r,m,0),m,0)[:len(x)]
def uiia():
    """La danse du chat : une composition originale, facon festival, calee image par image sur danse() de rendu.py (une image = T, un temps = 4 images).
    0 le chat accelere (montee) ; 8 la boite de nuit s'allume (la grosse caisse part) ; 32 gros plans et paroles (la melodie) ; 64 il court partout ; 80 il rebondit sur les murs ; 96 les cinq chats (choeur) ; 112 il s'emballe ; 118 il fonce dans le mur ; 124 choc.
    Mesure dans le moteur : une image dure 101 ms, et le son part 0,15 s apres la premiere image : tout est donc avance de AV"""
    def pose2(b,s,t0,g=1.0): i=int(max(0,t0-AV)*sr); m=min(len(s),len(b)-i); b[i:i+m]+=g*(s if s.ndim==2 else s[:,None])[:m]
    T=.101; AV=.15; N=124; L=int(sr*(N*T+1.2)); st=lambda: np.zeros((L,2)); vx,mus,lead,bas,kick,fx=(st() for _ in range(6)); q_=lambda d: np.arange(int(sr*d))/sr
    P=['u i i a - u i i a - u i a - u a'.split(),'o i i a i o o - o i i a i o i a'.split()]   # comme PAROLES dans images.py : une syllabe par image
    AC=[(40,(64,67,71)),(36,(64,67,72)),(43,(62,67,71)),(38,(62,66,69))]   # mi mineur, do, sol, re : 8 images chacun
    ME=[[76,76,79,83,0,81,81,79,76,0,74,76,79,0,78,74],[76,79,81,83,86,83,81,0,79,79,81,83,81,79,78,74]]   # la melodie, une note par syllabe
    acc=lambda f: AC[(f//8)%4]
    # --- la voix : elle suit la melodie ; elle est doublee dans les refrains, et a cinq voix quand il y a cinq chats
    for m in range(8):
        i=0
        while i<16:
            if P[m%2][i]=='-': i+=1; continue
            j=i
            while j<16 and P[m%2][j]!='-' and j-i<4: j+=1
            f=m*16+i
            if f<118:
                s=[(P[m%2][k],1) for k in range(i,j)]; h=[note(ME[m%2][k]-12) for k in range(i,j) for _ in (0,1)]; d=(j-i)*T+.02
                if f>=112: h=[x*1.06**(k+(f-112)) for k,x in enumerate(h)]   # il s'emballe : la voix monte
                pose2(vx,voix(s,h,d),f*T,.75 if 8<=f<32 or 64<=f<96 else 1.0)
                if 32<=f<64 or f>=96: pose2(vx,voix(s,[x*2 for x in h],d)[:,None]*[.35,.55],f*T+.008,.55)
                if 96<=f<112:
                    for r,p in ((.75,(.8,.2)),(1.26,(.2,.8)),(1.5,(.6,.4))): pose2(vx,voix(s,[x*r for x in h],d)[:,None]*p,f*T+.012*r,.5)
            i=j
    # --- la batterie
    t=q_(.36); gc=np.tanh(3.2*np.sin(2*np.pi*(41.2*t+150*(1-np.exp(-t*38))/38))*np.exp(-t*7.5))*np.clip((.36-t)*30,0,1)+.35*filtre(rg.normal(0,1,len(t)),1500,9000)*np.exp(-t*260)
    t=q_(.26); cl=sum(filtre(rg.normal(0,1,len(t)),800,8500)*np.exp(-np.clip(t-a,0,1)*(26 if a>.02 else 160))*(t>=a) for a in (0,.011,.024)); t=q_(.10); ch=filtre(rg.normal(0,1,len(t)),7000,17000)*np.exp(-t*38); t=q_(.05); chf=filtre(rg.normal(0,1,len(t)),8000,17000)*np.exp(-t*90); t=q_(1.8); cy=np.stack([filtre(rg.normal(0,1,len(t)),3500,16000) for _ in (0,1)],1)*np.exp(-t*2.6)[:,None]
    for f in range(8,118):
        a=f*T
        if f%4==0: pose2(kick,gc,a)
        if f%8==4: pose2(mus,cl,a,.55)
        if f%4==2: pose2(mus,ch,a,.42)
        pose2(mus,chf,a,.16+.08*(f%2)); f%2 or pose2(mus,chf,a+T/2,.07)
    for f in (8,32,64,96): pose2(fx,cy,f*T,.5)
    # roulements : avant le depart, avant les refrains, et a la fin quand il s'emballe
    for a,b,p in ((4,8,.5),(28,32,.5),(60,64,.5),(92,96,.5),(112,118,.5),(118,124,.25)):
        for k in np.arange(a,b,p): pose2(fx,cl,k*T,.12+.34*(k-a)/(b-a))
    # --- la basse, en contretemps, et les accords
    for f in range(8,118):
        a=f*T; b,c=acc(f)
        if f%4: n=int(sr*T*1.05); t=np.arange(n)/sr; e=np.clip(t*400,0,1)*np.clip((T*1.05-t)*120,0,1); x=np.tanh(1.8*(dent(note(b),n)+.7*dent(note(b)*1.006,n,.3)+.9*np.sin(2*np.pi*note(b)*t)))*e; pose2(bas,filtre(x,35,(700,1500,2600)[f%4-1]),a,(.5,.85,.65)[f%4-1])
        if f%2==0 and (32<=f<64 or f>=96) or f%8 in (0,3,6): d=.19; n=int(sr*d); t=np.arange(n)/sr; e=(np.clip(t*300,0,1)*np.exp(-t*7)*np.clip((d-t)*60,0,1))[:,None]; pose2(mus,filtre2(sum(nappe(x,n) for x in c),220,9000 if f>=32 else 1200+300*(f-8)/3)*e,a,.30)
    # --- la melodie : supersaw dans les refrains, petite boite a musique quand il court
    for f in range(32,118):
        m=ME[f//16%2][f%16]; a=f*T
        if not m: continue
        if f<64 or f>=96: n=int(sr*.15); t=np.arange(n)/sr; u=1.06**max(0,f-112); e=(np.clip(t*400,0,1)*np.exp(-t*5)*np.clip((.15-t)*70,0,1))[:,None]; pose2(lead,filtre2(nappe(m+12*np.log2(u),n,.013)+.6*nappe(m-12+12*np.log2(u),n,.010),300,11000)*e,a,.62)
        else: t=q_(.22); pose2(lead,(np.sin(2*np.pi*note(m+12)*t+2.2*np.exp(-t*30)*np.sin(2*np.pi*note(m+24)*t))*np.exp(-t*16))[:,None]*([.8,.5] if f%2 else [.5,.8]),a,.42)
    # --- les bruitages de l'animation
    t=q_(.8); mo=filtre(rg.normal(0,1,len(t)),900,11000)*(t/.8)**2+.35*dent(note(52)*2**(2*(t/.8)**2),len(t))*(t/.8); pose2(fx,mo[int(AV*sr):],0,.5)
    for k in range(7):   # un rebond a chaque saut de mur en mur
        a=(80+16*k/7)*T; t=q_(.2); pose2(fx,(np.sin(2*np.pi*(260*2**(k/7)*t+420*2**(k/7)*t*t*2.4))*np.exp(-t*11)*np.clip(t*300,0,1))[:,None]*([.9,.3],[.3,.9])[k%2],a,.5)
    t=q_(1.2); pose2(fx,filtre(rg.normal(0,1,len(t)),1200,12000)*(t/1.2)**2,112*T,.5); t=q_(.6); pose2(fx,(np.sin(2*np.pi*np.cumsum(500*2**(1.8*t/.6))/sr)*(t/.6))[:,None]*[.6,.6],118*T,.42)
    # --- le mixage : tout s'efface un peu a chaque coup de grosse caisse
    t=np.arange(L)/sr+AV; b=(t%(4*T))/(4*T); po=np.where((t>=8*T)&(t<118*T),.22+.78*np.clip(b/.45,0,1)**1.3,1)[:,None]
    v=vx/np.abs(vx).max(); ec=np.zeros_like(v); [ec.__setitem__(slice(int(k*3*T*sr),None),ec[int(k*3*T*sr):]+v[:-int(k*3*T*sr),::(-1)**k]*.24/k) for k in (1,2)]
    n=lambda x: x/(np.sqrt((x[int(3.3*sr):int(6.3*sr)]**2).mean())+1e-9); h=(.62*lead+.62*mus); w=.30*salle(v+.25*h/np.abs(h).max(),1.3)
    x=.135*n(vx)+.09*ec+w*.6*po+.070*n(lead)*po+.052*n(mus)*po+.062*n(bas)*po+.235*kick+fx*(np.where(t<.8,.24,.20*po[:,0])+.16*np.clip((t-112*T)/.6,0,1))[:,None]
    m=x.mean(1); k=filtre(m,20,140); s=x-np.stack([filtre(x[:,c],20,140) for c in (0,1)],1); x=s+k[:,None]   # les graves au milieu
    x=np.tanh(1.25*x/np.percentile(np.abs(x[int(3.3*sr):int(6.3*sr)]),99.5)); x*=np.clip((N*T+.02-t)*60,0,1)[:,None]; return x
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
    D=sys.argv[1]+'/Sounds'; wav(D+'/oia.wav',oia(),.7); wav(D+'/uiia.wav',uiia(),.45); wav(D+'/coupure.wav',coupure(),.6); wav(D+'/choc.wav',choc(),.85); print('sons ok')
