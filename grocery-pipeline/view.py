import json,sys,re
d=json.load(open('raw.json'))
flt=json.load(open('/tmp/flt.json'))
for k,(inc,exc) in flt.items():
  print('==',k)
  for st in ['store_a','store_b']:
    rows=[]
    for x in d[k][st] if isinstance(d[k][st],list) else []:
      if st=='store_a': r=f"A {x['name'][:50]} {x['size']}|${x['price']}{' CLUB' if x['club'] else ''}{' sp' if x['special'] else ''}|${x['unit']}/{x['cup']}|{x['unitType']}{' M' if x['multi'] else ''}"
      else: r=f"B {x['name'][:50]}|{x['price']} {x['per'] or ''}|{x['unit'] or ''}|{'was '+x['was'] if x['was'] else ''}"
      if not re.search(inc,r,re.I) or (exc and re.search(exc,r,re.I)): continue
      rows.append(r)
    for r in rows[:7]: print(' ',r)
