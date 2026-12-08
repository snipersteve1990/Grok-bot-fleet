Z=0
def tick(now, s, sen, start=False):
    on=[]
    for k in ('h','t'):
        v=sen[k]; rep=sen[k+'_rep']
        if v is None: on.append(sen[k+'_chg'])
        elif now-rep>180: on.append(rep)
    problem=bool(on); onset=min(on) if on else Z
    gap = start or s['last_tick']<1 or now-s['last_tick']>150
    s['last_tick']=now
    prev=s['off_since']
    off=(min(prev,onset) if prev>Z else onset) if problem else Z
    fault=problem and now-off>=180
    tts=problem and now-off>=600 and (s['last_tts']==Z or now-s['last_tts']>=3600)
    act=[]
    if problem or gap:
        s['hq']=False; s['tq']=False
    if problem:
        for k in ('hi','lo','cold','warm'): s[k]=Z
    else:
        rh,t=sen['h'],sen['t']
        for k,c in (('hi',rh>=70),('lo',rh<=65),('cold',t<16),('warm',t>17)):
            s[k]=(now if (gap or s[k]==Z) else s[k]) if c else Z
        q=lambda k,d: s[k]>Z and now-s[k]>=d
        if q('hi',120): s['rh']=True; s['hq']=True
        elif q('lo',180): s['rh']=False; s['hq']=True
        if q('cold',120): s['cold_l']=True; s['tq']=True
        elif q('warm',300): s['cold_l']=False; s['tq']=True
    s['off_since']=off
    if tts: s['last_tts']=now; act.append('TTS')
    if not problem: s['last_tts']=Z
    if fault!=s['fault']: s['fault']=fault; act.append('NOTIFY_FAULT' if fault else 'DISMISS_FAULT')
    if sen['pause']: d=None
    elif fault: d='on'
    elif problem: d=None
    elif not s['tq']: d=None
    elif s['cold_l']: d='off'
    elif not s['hq']: d=None
    else: d='on' if s['rh'] else 'off'
    dwell=now-sen['fan_chg']>=180
    if d and d!=sen['fan'] and (dwell or (d=='on' and fault)): act.append('FAN_'+d.upper())
    return act
