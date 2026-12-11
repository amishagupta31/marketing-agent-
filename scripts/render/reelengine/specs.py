import json,glob
V={int(l.split()[0]):'/home/claude/newcontent/raw/New Folder With Items/'+l.split()[1] for l in open('/tmp/vlist.txt')}
ST='/home/claude/newcontent/st/'
A='/home/claude/newcontent/au/voA.mp3';B='/home/claude/newcontent/au/voB.mp3'
AP='/home/claude/newcontent/au/applause.mp3';WH='/home/claude/sfx/whoosh.mp3'
segA=[(0.00,2.28),(3.94,4.73),(5.83,9.17),(10.43,12.76),(13.85,15.35),(16.30,18.94),(19.99,22.65),(23.71,24.32),(25.35,26.74),(27.65,28.54),(29.49,30.85),(31.91,34.59)]
segB=[tuple(map(float,l.split()[:2])) for l in """0.00 3.20
4.82 6.68
7.87 10.16
11.22 13.58
14.65 17.39
18.33 21.38
22.33 23.94
24.96 27.61
28.57 30.41
31.48 33.36
34.37 37.84
38.81 40.54
41.58 43.46
44.41 46.03
46.97 49.90
50.95 53.62
54.72 57.34
58.39 60.67
61.67 64.41
65.41 68.91""".split('\n')]
def img(n,d,thak=False): return {'kind':'img','src':ST+n,'dur':d,'thak':thak}
def vid(i,st,d,land=False,vol=0.14,crop=None,lz=1): return {'kind':'vid','src':V[i],'start':st,'dur':d,'land':land,'vol':vol,'crop':crop,'lz':lz}
stack=[f.split('/')[-1] for f in sorted(glob.glob(ST+'stack_*.jpg')) if not any(x in f for x in ['_13','_65','_37','_28','_47','_69','_25','_45','_27','_59'])]
specs=[]
# R1 har jagah
shots=[img('stack_37.jpg',2.6)]+[img(n,round(2.4/9,3),True) for n in stack[:9]]+[img(n,round(3.52/(len(stack[9:])+1),3),True) for n in stack[9:]]+[img('stack_13.jpg',round(3.52/(len(stack[9:])+1),3),True)]+[img('stack_06.jpg',2.7),img('stack_47.jpg',1.9),img('stack_45.jpg',4.3)]
t1=2.6;t2=t1+2.4;t3=t2+3.52;t4=t3+2.7;t5=t4+1.9;T=t5+4.3
specs.append({'name':'reel_gomax_har_jagah','vo':A,'shots':shots,
 'stickers':[dict(t0=0,t1=t1,a='Aaj kal har godown mein',b='kya dikh raha hai?',bs=104),dict(t0=t1,t1=t2,a='',b='GoMax.',bs=200),dict(t0=t2,t1=t3,a='Dukaan pe. Godown mein.',b='Site pe.'),dict(t0=t3,t1=t4,a='Mistri ka bharosa,',b='har bag mein'),dict(t0=t4,t1=t5,a='Aap abhi bhi',b='soch rahe ho?'),dict(t0=t5,t1=T,end=1,a='Comment karo',b='GOMAX',cta='Dealer bhai ko bhejo ➜')],
 'lines':[(0.15,)+segA[0],(t1+0.1,)+segA[1],(t2+0.1,)+segA[2],(t3+0.1,)+segA[3],(t4+0.1,)+segA[4],(t5+0.2,)+segA[5]],'sfx':[(WH,t5-0.3,0.3)]})
# Sampling
sh=[vid(15,139,2.9,crop=(0.1,0.15,0.8,0.8)),vid(15,12,1.8),vid(15,40,2.4),vid(15,124,2.6),vid(15,136,3.0),img('stack_69.jpg',4.0)]
c=[0];[c.append(c[-1]+s['dur']) for s in sh]
specs.append({'name':'reel_epoxy_sampling_site','vo':A,'shots':sh,
 'stickers':[dict(t0=c[0],t1=c[1],a='Epoxy ka asli sampling,',b='site pe dekho',bs=112),dict(t0=c[1],t1=c[2],a='',b='Pack kholo.',pos='bottom'),dict(t0=c[2],t1=c[3],a='',b='Achhe se mix karo.',bs=96,pos='bottom'),dict(t0=c[3],t1=c[4],a='',b='Joint mein bharo.',bs=110),dict(t0=c[4],t1=c[5],a='',b='Upar se saaf karo.',bs=104),dict(t0=c[5],t1=c[6],end=1,a='Aapke ghar ka joint',b='kaisa hai?',cta='Comment karo 👇')],
 'lines':[(c[i]+(0.15 if i==0 else 0.1),)+segA[6+i] for i in range(6)],'sfx':[(WH,c[5]-0.3,0.3)]})
def meet(name,sh,stk,lb,extra=[]):
  c=[0];[c.append(c[-1]+s['dur']) for s in sh]
  # stickers given as list of (shot_from, shot_to, dict)
  S=[];L=[]
  for k,(f,t,d,li) in enumerate(stk):
    d=dict(d);d['t0']=c[f];d['t1']=c[t];S.append(d);L.append((c[f]+(0.15 if f==0 else 0.1),)+segB[li])
  specs.append({'name':name,'vo':B,'shots':sh,'stickers':S,'lines':L,'sfx':[(AP,c[-2]-1.2,0.35),(WH,c[-2]-0.3,0.3)]+extra})
kan=['kanak_08.jpg','kanak_10.jpg','kanak_17.jpg','kanak_46.jpg']
meet('reel_meet_kanak',[vid(1,1,3.6,crop=(0.15,0.38,0.7,0.62)),vid(16,0.5,2.3,land=True,lz=2.8),vid(11,1,2.7,crop=(0.1,0.3,0.8,0.7))]+[vid(1,7,1.3,crop=(0.15,0.38,0.7,0.62)),vid(11,4,1.3,crop=(0.1,0.3,0.8,0.7))]+[vid(16,4,3.8,land=True,lz=2.8)],
 [(0,1,dict(a='Ek hall…',b='aur saare apne mistri bhai',bs=78),0),(1,2,dict(a='Naye products,',b='live dekhe'),1),(2,3,dict(a='Sawaal pooche,',b='seedhe jawab mile',bs=104),2),(3,5,dict(a='Yeh hai GoMax ki',b='mistri meet'),3),(5,6,dict(end=1,a='Agli meet mein aana hai?',b='Comment karo',cta='MEET 👇'),4)],0)
cl=sorted(glob.glob(ST+'cloth_*.jpg'))[:6]
meet('reel_meet_stage_demo',[vid(9,2,3.4,land=True,lz=2.5),vid(9,14,1.9,land=True,lz=2.5),vid(10,20,2.9)]+[img(n.split('/')[-1],0.36,True) for n in cl]+[img('trainer_26.jpg',3.6)],
 [(0,1,dict(a='Stage pe bulaya…',b='aur haath se karke dikhaya',bs=78),5),(1,2,dict(a='Mistri ne',b='khud try kiya'),6),(2,3,dict(a='Galti bhi pakdi,',b='sahi tareeka bhi seekha',bs=84),7),(3,9,dict(a='Seekhna,',b='sabke saamne'),8),(9,10,dict(end=1,a='Apne mistri dost ko',b='tag karo',cta='👇'),9)],0)
meet('reel_meet_green_hall',[vid(17,1,3.8),vid(6,8,2.0),img('stack_06.jpg',2.1)]+[img(n,0.95,True) for n in ['green_20.jpg','green_43.jpg']]+[img('green_43.jpg',3.8)],
 [(0,1,dict(a='Hall bhara hua tha…',b='sirf ek baat seekhne ke liye',bs=74),10),(1,2,dict(a='Tile ko pakka',b='kaise lagayein'),11),(2,3,dict(a='Sahi bag,',b='sahi tareeka'),12),(3,5,dict(a='GoMax',b='mistri meet'),13),(5,6,dict(end=1,a='Aapke area mein meet chahiye?',b='Comment karo',cta='MEET 👇'),14)],0)
meet('reel_meet_banquet',[vid(14,3,3.0),vid(14,45,2.9),{'kind':'vid','src':V[3],'start':3,'dur':2.5,'land':False,'vol':0.14,'crop':None,'lz':1},vid(18,43,3.1),vid(14,3,4.0)],
 [(0,1,dict(a='Kaam ke baad,',b='ek shaam apne liye',bs=96),15),(1,2,dict(a='Baatein, sawaal,',b='aur naya gyaan'),16),(2,3,dict(a='Thekedaar aur mistri,',b='ek saath'),17),(3,4,dict(a='Kyunki achha kaam,',b='achhi team se hota hai',bs=84),18),(4,5,dict(end=1,a='Agli meet mein aana hai?',b='Comment karo',cta='MEET 👇'),4)],0)
FONTS={'reel_gomax_har_jagah':dict(fb='Gloock',fa='Instrument Serif'),'reel_epoxy_sampling_site':dict(fb='Fraunces',fa='Instrument Serif'),'reel_meet_kanak':dict(fb='Playfair Display',fa='Caveat',fai='0'),'reel_meet_stage_demo':dict(fb='Rozha One',fa='Mukta',fai='0'),'reel_meet_green_hall':dict(fb='Dm Serif Display',fa='Instrument Serif'),'reel_meet_banquet':dict(fb='Bodoni',fa='Corm')}
AU='/home/claude/gomax_marketing_agent/assets/audio/'
BED={'reel_gomax_har_jagah':'power_dhol.mp3','reel_epoxy_sampling_site':'power_anthem.mp3','reel_meet_kanak':'power_dhol.mp3','reel_meet_stage_demo':'power_anthem.mp3','reel_meet_green_hall':'power_dhol.mp3','reel_meet_banquet':'power_anthem.mp3'}
BROLL={'reel_gomax_har_jagah':[img('stack_44.jpg',1.4),img('stack_40.jpg',1.4)],
 'reel_epoxy_sampling_site':[vid(15,60,1.6),vid(15,145,1.8)],
 'reel_meet_kanak':[vid(1,12,2.0,crop=(0.15,0.38,0.7,0.62)),vid(11,5,2.0,crop=(0.1,0.3,0.8,0.7))],
 'reel_meet_stage_demo':[vid(10,50,2.5),vid(9,19,2.0,land=True,lz=2.5)],
 'reel_meet_green_hall':[vid(19,5,2.2),vid(12,3,2.2)],
 'reel_meet_banquet':[vid(14,20,2.2),vid(18,10,2.2)]}
for sp in specs:
  br=BROLL[sp['name']];add=sum(b['dur'] for b in br)
  endt=sp['stickers'][-1]['t0']
  sp['shots']=sp['shots'][:-1]+br+sp['shots'][-1:]
  sp['stickers'][-2]['t1']=round(sp['stickers'][-2]['t1']+add,3)
  sp['stickers'][-1]['t0']=round(sp['stickers'][-1]['t0']+add,3);sp['stickers'][-1]['t1']=round(sp['stickers'][-1]['t1']+add,3)
  sp['lines']=[tuple(l) if l[0]<endt else (l[0]+add,)+tuple(l[1:]) for l in sp['lines']]
  sp['sfx']=[(f,(t+add if t>=endt-1.5 else t),v) for f,t,v in sp['sfx']]+[(AU+'power_impact.mp3',0.0,0.35),(AU+'power_impact.mp3',endt+add,0.3)]
  sp['font']=FONTS[sp['name']];sp['bed']=AU+BED[sp['name']]
for s in specs: json.dump(s,open(s['name']+'.json','w'))
print([s['name'] for s in specs])
