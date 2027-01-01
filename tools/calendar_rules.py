"""Works out tithi, star and festival dates for Tirumala from the positions of the Sun and Moon.
Needs: pip install pyswisseph      Use: python3 tools/calendar_rules.py 2030"""
import swisseph as swe,datetime as D,sys
swe.set_sid_mode(swe.SIDM_LAHIRI);geo=(79.347,13.683,853);F=swe.FLG_MOSEPH;S=F|swe.FLG_SIDEREAL
el=lambda j:(swe.calc_ut(j,1,F)[0][0]-swe.calc_ut(j,0,F)[0][0])%360
ras=lambda j:int(swe.calc_ut(j,0,S)[0][0]//30);nak=lambda j:int(swe.calc_ut(j,1,S)[0][0]/(360/27));tith=lambda j:int(el(j)/12)+1
def nm(j,s):
    x=j-el(j)/12.19 if s<0 else j+(360-el(j))/12.19
    for _ in range(12):
        e=el(x);e=e-360 if e>180 else e;x-=e/12.19
    return x
def month(j):
    a=nm(j,-1);b=nm(j,1)
    if a>j+1e-6:a=nm(j-2,-1)
    if b<a+20:b=nm(a+2,1)
    return (ras(a)+1)%12,ras(a)==ras(b)
j0=lambda d:swe.julday(d.year,d.month,d.day,0)-5.5/24
I={};
def info(d):
    if d in I:return I[d]
    j=j0(d);sr=swe.rise_trans(j,0,swe.CALC_RISE,geo,1010,25,F)[1][0];ss=swe.rise_trans(sr,0,swe.CALC_SET,geo,1010,25,F)[1][0];n=swe.rise_trans(ss,0,swe.CALC_RISE,geo,1010,25,F)[1][0];L=ss-sr
    q=dict(sr=sr,ss=ss,md=sr+L/2,ap=sr+.7*L,pd=ss+1.2/24,ni=(ss+n)/2,dawn=sr-1/24,noon=j+.5)
    q['T']={w:tith(q[w]) for w in('sr','md','ap','pd','ni','dawn','noon')};q['m']=month(sr);q['n']=nak(sr);q['r']=ras(sr);I[d]=q;return q
A,Z=D.date(2017,12,1),D.date(2037,1,31);one=D.timedelta(1);days=[A+one*i for i in range((Z-A).days+1)]
for d in days:info(d)
# name, Telugu month (0 = Chaitra), tithi (1-30), moment that decides it, first or last day
R=[('Sri Panchami (Vasant Panchami)',10,5,'sr',0),
   ('Ratha Saptami',10,7,'dawn',0),
   ('Bhishma Ekadashi',10,11,'sr',0),
   ('Maha Sivaratri',10,29,'ni',0),
   ('Holi (Phalguna Pournami)',11,15,'sr',0),
   ('Ugadi',0,1,'sr',0),
   ('Sri Rama Navami',0,9,'sr',0),
   ('Akshaya Tritiya',1,3,'md',0),
   ('Narasimha Jayanthi',1,14,'pd',0),
   ('Hanuman Jayanthi',1,25,'ap',0),
   ('Eruvaka Pournami',2,15,'sr',0),
   ('Tholi Ekadashi',3,11,'sr',0),
   ('Guru Pournami',3,15,'sr',0),
   ('Naga Panchami',4,5,'sr',0),
   ('Rakhi Pournami',4,15,'sr',0),
   ('Sri Krishna Ashtami',4,23,'ni',0),
   ('Polala Amavasya',4,30,'sr',0),
   ('Vinayaka Chavithi',5,4,'md',0),
   ('Ananta Chaturdashi',5,14,'sr',0),
   ('Mahalaya Amavasya',5,30,'ap',0),
   ('Devi Navaratri begins',6,1,'sr',0),
   ('Durgashtami',6,8,'pd',0),
   ('Maharnavami',6,9,'ap',0),
   ('Vijaya Dasami',6,10,'ap',0),
   ('Atla Tadde',6,18,'sr',0),
   ('Dhana Trayodashi',6,28,'pd',0),
   ('Naraka Chaturdashi',6,29,'dawn',0),
   ('Deepavali',6,30,'pd',0),
   ('Bhagini Hasta Bhojanam',7,2,'ap',1),
   ('Nagula Chavithi',7,4,'md',0),
   ('Ksheerabdi Dwadashi',7,12,'sr',0),
   ('Karthika Pournami',7,15,'pd',0),
   ('Subrahmanya Shashti',8,6,'sr',0),
   ('Dattatreya Jayanthi',8,15,'pd',0)]
def find(y,m,t,w,p):
    c=[d for d in days if d.year==y and I[d]['T'][w]==t and month(I[d][w])==(m,False)]
    if not c and w=='sr':   # tithi begins and ends between two sunrises: the day it runs on
        c=[d for d in days if d.year==y and month(I[d]['md'])==(m,False) and I[d]['T']['sr']==(t-1 or 30) and info(d+one)['T']['sr']==t%30+1]
    if not c:               # never current at the deciding moment: the day on which it covers more of sunrise to midnight
        q=[]
        for d in days:
            if d.year!=y:continue
            v=info(d);n=sum(tith(v['sr']+h/24)==t and month(v['sr']+h/24)==(m,False) for h in range(0,18))
            if n:q.append((n,d))
        c=[max(q)[1]] if q else [];NOTE.append((y,m,t,w,str(c[0]) if c else None,[(n,str(d)) for n,d in q]))
    return (c[-1] if p else c[0]) if c else None
def easter(y):
    a=y%19;b,c=divmod(y,100);d,e=divmod(b,4);g=(8*b+13)//25;h=(19*a+b-d-g+15)%30;i,k=divmod(c,4);l=(32+2*e+2*i-h-k)%7;m=(a+11*h+19*l)//433;n=(h+l-7*m+90)//25;return D.date(y,n,(h+l-7*m+33*n+19)%32)
def hijri():   # first day of each Islamic month seen from India, roughly
    out=[];x=nm(j0(D.date(2026,2,25)),-1);k=8                       # Ramadan 1447 began about 18-19 Feb 2026
    while x<j0(Z):
        y,m,dd,h=swe.revjul(x+5.5/24);d=D.date(y,m,dd)
        while info(d)['ss']-x<20/24:d+=one
        out.append((k%12,d+one));x=nm(x+3,1);k+=1
    return out
H=hijri();NOTE=[]
def year(y):
    f={n:find(y,m,t,w,p) for n,m,t,w,p in R};e={}
    jan=[D.date(y,1,i) for i in range(10,18)];ing=next(d for d in jan if ras(j0(d)+.5)==9);f['Makara Sankranti']=ing   # Sun enters Makara before noon: same day, else next
    f['Bhogi']=ing-one;f['Kanuma']=ing+one;f['Mukkanuma']=ing+2*one
    f['Saraswati Puja (Moola star)']=next((d for d in days if d.year==y and I[d]['m']==(6,False) and I[d]['T']['sr']<=10 and I[d]['n']==18),None)
    f['Dhanurmasam begins']=next(d for d in days if d.year==y and d.month==12 and I[d]['r']==8)-one
    rp=f['Rakhi Pournami'];f['Vara Lakshmi Vratham']=rp-one*((rp.weekday()-4)%7 or 7)
    vd=f['Vijaya Dasami'];sv=[d for d in days if d.year==y and I[d]['r']==5 and I[d]['n']==21]
    adh=any(I[d]['m'][1] for d in days if d.year==y)
    e['br']=[sv[0],vd] if adh and (vd-sv[0]).days>10 else [vd]
    e['vd']=[d for d in days if d.year==y and I[d]['r']==8 and I[d]['T']['sr']==11]+[d for d in days if d.year==y and I[d]['r']==8 and I[d]['T']['sr']==10 and info(d+one)['T']['sr']==12]
    u=[d for d in days if d.year==y and I[d]['T']['noon']==11 and I[d]['m'][0]==7 and not I[d]['m'][1]] or [find(y,7,11,'sr',0)]
    g=[d for d in days if d.year==y and I[d]['T']['noon']==15 and I[d]['r']==7] or [d for d in days if d.year==y and I[d]['T']['pd']==15 and I[d]['r']==7]
    e['sd']=[(e['br'][0]-8*one,'Dhwajarohanam'),(u[0],'Uttana Ekadashi'),(g[-1] if g else None,'Karthika Deepotsavam')]
    e['cp']=find(y,0,15,'sr',0);e['gf']=easter(y)-2*one
    e['is']=[(d,'Eid-ul-Fitr') for k,d in H if k==9 and d.year==y]+[(d+9*one,'Bakrid') for k,d in H if k==11 and (d+9*one).year==y]+[(d+9*one,'Muharram') for k,d in H if k==0 and (d+9*one).year==y]+[(d+11*one,'Milad-un-Nabi') for k,d in H if k==2 and (d+11*one).year==y]
    e['ad']=sorted({I[d]['m'][0] for d in days if d.year==y and I[d]['m'][1]});return f,e
if __name__=='__main__':
    y=int(sys.argv[1]) if len(sys.argv)>1 else 2028
    f,e=year(y)
    for n,d in sorted(f.items(),key=lambda a:str(a[1])):print(d,n)
    print('Brahmotsavam ends',*e['br']);print('Vaikunta Ekadashi',*e['vd']);print(*(f'{n}: {d}' for d,n in e['sd']),sep='\n')
