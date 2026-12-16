"""Public ATS and optional Firecrawl discovery. All output is unreviewed; no email sends."""
import argparse, json, os, time, urllib.request, urllib.parse, re
from datetime import datetime, timezone
from html import unescape
from pathlib import Path

KEYWORDS = re.compile(r'forensic|fingerprint|crime scene|toxicolog|dna|genetic|microbiolog|biolog|laboratory|cybercrime|digital evidence', re.I)
ENTRY = re.compile(r'\bintern(?:ship)?\b|\btrainee\b|\bstudent\b', re.I)

def request(url, data=None, headers=None):
    h={'User-Agent':'InternshipDiscovery/0.1','Accept':'application/json',**(headers or {})}
    if data is not None: h['Content-Type']='application/json'
    with urllib.request.urlopen(urllib.request.Request(url, data=None if data is None else json.dumps(data).encode(), headers=h),timeout=25) as res:
        return json.load(res)

def clean(s): return unescape(re.sub(r'<[^>]*>', ' ', s or ''))
def normalized(vendor, company, item):
    if vendor=='greenhouse':
        title=item.get('title'); url=item.get('absolute_url'); loc=(item.get('location') or {}).get('name'); desc=clean(item.get('content')); posted=None; ident=item.get('id')
    elif vendor=='lever':
        title=item.get('text'); url=item.get('hostedUrl'); loc=(item.get('categories') or {}).get('location'); desc=item.get('descriptionPlain') or clean(item.get('description')); posted=None; ident=item.get('id')
    else:
        title=item.get('title'); url=item.get('jobUrl'); loc=item.get('location'); desc=item.get('descriptionPlain') or clean(item.get('descriptionHtml')); posted=item.get('publishedAt'); ident=item.get('id') or url
    if not title or not url or not ENTRY.search(title) or not KEYWORDS.search(title+' '+desc): return None
    return {'canonical_key':f'{vendor}:{company}:{ident}', 'title':title,'company_name':company,'location':loc,'url':url,'source_url':url,'posted_at':posted,'description':desc[:20000],'lead_type':'vacancy','verification':'active','eligibility':'review','source':vendor,'why':'Employer board listing; mandatory skills, geography and dates require full review.'}

def fetch_board(board):
    vendor=board['vendor']; handle=urllib.parse.quote(board['handle'],safe=''); company=board['company']
    if vendor=='greenhouse': items=request(f'https://boards-api.greenhouse.io/v1/boards/{handle}/jobs?content=true')['jobs']
    elif vendor=='lever': items=request(f'https://api.lever.co/v0/postings/{handle}?mode=json')
    elif vendor=='ashby': items=request(f'https://api.ashbyhq.com/posting-api/job-board/{handle}')['jobs']
    else: raise ValueError('Unsupported vendor: '+vendor)
    return [r for item in items if (r:=normalized(vendor,company,item))]

def firecrawl_search(query):
    key=os.environ['FIRECRAWL_API_KEY']
    res=request('https://api.firecrawl.dev/v2/search',{'query':query,'limit':5},{'Authorization':'Bearer '+key})
    if res.get('success') is False: raise RuntimeError('Firecrawl search failed')
    data=res.get('data',{}); rows=data.get('web',[]) if isinstance(data,dict) else data
    return [{'title':r.get('title'),'url':r.get('url'),'source_url':r.get('url'),'description':r.get('description'),'source':'firecrawl_search','verification':'unverified','eligibility':'review'} for r in rows if r.get('url')]

def main():
    p=argparse.ArgumentParser(); p.add_argument('--boards',default='boards.json');p.add_argument('--output',default='candidates.json');p.add_argument('--firecrawl-query',action='append',default=[]);a=p.parse_args()
    boards=json.loads(Path(a.boards).read_text()); results=[];errors=[]
    for board in boards:
        try: results.extend(fetch_board(board))
        except Exception as e: errors.append({'source':board.get('vendor'),'company':board.get('company'),'error':str(e)})
        time.sleep(1)
    for q in a.firecrawl_query:
        try: results.extend(firecrawl_search(q))
        except Exception as e: errors.append({'source':'firecrawl','error':str(e)})
    seen=set(); unique=[]
    for r in results:
        key=r.get('canonical_key') or r['url'].split('#')[0]
        if key not in seen: seen.add(key);unique.append(r)
    Path(a.output).write_text(json.dumps({'checked_at':datetime.now(timezone.utc).isoformat(),'candidates':unique,'errors':errors},indent=2),encoding='utf-8')
    print(f'{len(unique)} review candidates, {len(errors)} source errors')
if __name__=='__main__': main()
