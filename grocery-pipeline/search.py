import json,sys,re,html,urllib.request,urllib.parse,time,os,subprocess
# Base URLs come from the environment so no real retailer endpoints are hard-coded here.
# STORE_A_BASE: site with a JSON search API. STORE_B_BASE: server-rendered shop site.
STORE_A_BASE=os.environ.get('STORE_A_BASE','https://store-a.example.invalid')
STORE_B_BASE=os.environ.get('STORE_B_BASE','https://store-b.example.invalid')
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'
def store_a(q,n=24):
    u=STORE_A_BASE+'/api/v1/products?'+urllib.parse.urlencode({'target':'search','search':q,'inStockProductsOnly':'false','size':n})
    for t in range(4):
        try:
            o=subprocess.run(['curl','-s','-m','40','--compressed','-A',UA,'-H','x-requested-with: OnlineShopping.WebApp','-H','Accept: application/json','-b','/tmp/store_a_cookies',u],capture_output=True,timeout=60).stdout
            d=json.loads(o); break
        except Exception as e: time.sleep(2)
    else: raise Exception('store_a fail')
    out=[]
    for p in d['products']['items']:
        if p.get('type')!='Product': continue
        pr=p['price']; sz=p.get('size') or {}
        out.append(dict(store='A',name=f"{p.get('brand','')} {p['name']}",size=sz.get('volumeSize') or sz.get('packageType'),price=pr['salePrice'],orig=pr['originalPrice'],club=pr.get('isClubPrice'),special=pr.get('isSpecial'),unit=sz.get('cupPrice'),cup=sz.get('cupMeasure'),unitType=p.get('unit'),sku=p['sku'],url=f"{STORE_A_BASE}/shop/productdetails?stockcode={p['sku']}",avail=p.get('availabilityStatus'),multi=(pr.get('discount') or {})))
    return out
def store_b(q):
    u=STORE_B_BASE+'/search?'+urllib.parse.urlencode({'q':q})
    s=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=30).read().decode()
    out=[]
    for blk in s.split('<div class="TalkerGrid__Item"')[1:]:
        name=re.search(r'talker__product-name">([^<]*)',blk); href=re.search(r'href="(/lines/[^"]*)"',blk)
        sell=re.search(r'price__sell"[^>]*>([^<]*)',blk); units=re.search(r'price__units weak">\s*([^<]*)',blk)
        was=re.search(r'talker__prices__was weak">\s*([^<]*)',blk); cmp_=re.search(r'talker__prices__comparison[^"]*">([^<]*)',blk)
        cls=re.search(r'class="talker ([^"]*)"',blk)
        out.append(dict(store='B',name=html.unescape(name.group(1)) if name else None,price=sell.group(1).strip() if sell else None,per=units.group(1).strip() if units else None,was=was.group(1).strip() if was else None,unit=cmp_.group(1) if cmp_ else None,tags=cls.group(1)[:80] if cls else '',url=STORE_B_BASE+href.group(1) if href else None))
    return out
if __name__=='__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)) or '.')
    items=json.load(open('queries.json'))
    res=json.load(open('raw.json')) if os.path.exists('raw.json') else {}
    for key,q in items.items():
        r=res.get(key,{})
        for nm,f in [('store_a',lambda: store_a(q)),('store_b',lambda: store_b(q))]:
            if isinstance(r.get(nm),list): continue
            try: r[nm]=f()
            except Exception as e: r[nm]=f'ERR {e}'
        res[key]=r; print(key, {k:(len(v) if isinstance(v,list) else v) for k,v in r.items()},flush=True)
        json.dump(res,open('raw.json','w'))
