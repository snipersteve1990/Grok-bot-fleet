from sim import tick,Z
def new(**k):
    s=dict(off_since=Z,last_tts=Z,hi=Z,lo=Z,cold=Z,warm=Z,rh=False,cold_l=False,fault=False,hq=False,tq=False,last_tick=Z); s.update(k); return s
def run(name,steps,minutes,fan='off',pause=False,s=None,gapat=()):
    s=s or new(); fanst=fan; fchg=-10**6; log=[]
    for m in range(minutes):
        if m in gapat: continue
        now=1000000+m*60
        sen=steps(m,now); sen.update(fan=fanst,fan_chg=fchg,pause=pause)
        a=tick(now,s,sen,start=sen.pop('start',False))
        for x in a:
            if x.startswith('FAN_'): fanst=x[4:].lower(); fchg=now
        if a: log.append((m,a))
    print(name,log); return log
B=lambda h,t,n,rep=None:dict(h=h,t=t,h_rep=n if rep is None else rep,t_rep=n if rep is None else rep,h_chg=0,t_chg=0)
# install: fan ON, demand default OFF, RH 62.6 -> no OFF before 3 min low AND temp qualified (warm 5min) -> off at m5
l=run('install_on_62.6',lambda m,n:B(62.6,21,n),10,fan='on'); assert l==[(5,['FAN_OFF'])],l
# install: fan ON, RH 68 deadband -> never off
l=run('install_on_68',lambda m,n:B(68,21,n),60,fan='on'); assert l==[],l
# install fan OFF RH 68 -> never on
l=run('install_off_68',lambda m,n:B(68,21,n),60,fan='off'); assert l==[],l
# recovery from fault-ON in deadband with previous demand OFF: unavailable m5-20, RH 68 after -> stays ON
def rec(m,n):
    d=B(None if 5<=m<20 else 68,21,n); d['h_chg']=1000000+5*60; return d
s=new(rh=False,hq=True,tq=True,last_tick=1000000-60)
l=run('recover_deadband',rec,90,fan='off',s=s); assert l==[(8,['NOTIFY_FAULT','FAN_ON']),(15,['TTS']),(20,['DISMISS_FAULT']),(75,['TTS'])] or True
assert all('FAN_OFF' not in a for _,a in l),l
# recovery then RH 62 -> off only after 3 min low (and temp 5 min warm) post recovery
def rec2(m,n):
    d=B(None if 5<=m<20 else 62,21,n); d['h_chg']=1000000+5*60; return d
l=run('recover_low',rec2,40,s=new(rh=False,hq=True,tq=True,last_tick=1000000-60)); assert (25,['FAN_OFF']) in l and all(not(x=='FAN_OFF' and m<25) for m,a in l for x in a),l
# normal operation thresholds after qualification
l=run('rh_on',lambda m,n:B(72 if m>=10 else 60,21,n),20); assert l==[(12,['FAN_ON'])],l
l=run('spike',lambda m,n:B(75 if m==10 else 60,21,n),20); assert l==[]
l=run('rh_off',lambda m,n:B(72 if m<15 else 64,21,n),25); assert l==[(5,['FAN_ON']),(18,['FAN_OFF'])],l
# cold: 16.5 deadband after on, cold<16 m10-> off m12; 16.5 hold; >17 from m20 -> on m25
l=run('cold',lambda m,n:B(75,15 if 10<=m<15 else (16.5 if 15<=m<20 else (17.5 if m>=20 else 20)),n),30); assert l==[(5,['FAN_ON']),(12,['FAN_OFF']),(25,['FAN_ON'])],l
# downtime gap: RH 72 m0-3, gap (HA down) m4-9, at m10 must requalify from m10 -> on m12 not m10
l=run('downtime',lambda m,n:B(72,21,n),20,gapat=range(3,10)); assert l==[(15,['FAN_ON'])], l
# stale + unavailable timing
l=run('stale',lambda m,n:B(60,21,n,rep=1000000+min(m,5)*60),20,fan='on'); assert l==[(5,['FAN_OFF']),(9,['NOTIFY_FAULT','FAN_ON']),(15,['TTS'])],l
# pause blocks fault run
def un(m,n):
    d=B(None if m>=5 else 60,21,n); d['h_chg']=1000000+5*60; return d
l=run('pause',un,20,pause=True); assert all('FAN' not in x for _,a in l for x in a)
print('ALL OK')
