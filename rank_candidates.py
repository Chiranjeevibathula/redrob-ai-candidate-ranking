#!/usr/bin/env python3
import json, csv, re, argparse, math
from pathlib import Path
from datetime import date, datetime
AS_OF=date(2026,5,24)

CORE = {
 'embedding','embeddings','sentence-transformers','openai embeddings','bge','e5','retrieval','rag','ranking','ranker','learning-to-rank','reranking','re-ranking','vector','vector database','faiss','pinecone','weaviate','qdrant','milvus','opensearch','elasticsearch','hybrid search','bm25','search','llm','llms','fine-tuning','lora','qlora','peft','python','evaluation','ndcg','mrr','map','a/b','ab testing','offline benchmarks'
}
VDB={'faiss','pinecone','weaviate','qdrant','milvus','opensearch','elasticsearch','vector database','vector search'}
NEG={'research scientist','academic','phd researcher','research-only','professor','lecturer','intern','student','hr manager','content writer','sales','marketing','recruiter','designer'}
SHIP={'production','deployed','shipped','real users','scale','a/b','metrics','on-call','owned','implemented','built','launched','product','customer','recruiter'}
STARTUP={'startup','series a','early-stage','founding','0 to 1','0-1'}
SERVICES={'tcs','infosys','wipro','accenture','cognizant','capgemini','mindtree','ltimindtree','hcl','tech mahindra','genpact'}
PRODUCT_INDUSTRIES={'software','internet','fintech','e-commerce','saas','ai/ml','conversational ai','healthtech ai','edtech','food delivery','insurance tech','media','transportation'}
NONIR={'computer vision','image classification','opencv','yolo','speech recognition','asr','tts','robotics'}
INDIA_BONUS={'india','pune','noida','bangalore','bengaluru','hyderabad','delhi','gurgaon','gurugram','mumbai','chennai'}
PROF={'beginner':0.3,'intermediate':0.6,'advanced':1.0,'expert':1.15}

def norm(s): return (s or '').lower()
def has_any(text, terms): return sum(1 for t in terms if t in text)
def clip(x,a=0,b=1): return max(a,min(b,x))
def parse_date(s):
    try: return datetime.strptime((s or '')[:10],'%Y-%m-%d').date()
    except Exception: return None
def service_product_ratios(hist):
    total=sum(h.get('duration_months') or 0 for h in hist) or 1
    prod=serv=start=0
    for h in hist:
        d=h.get('duration_months') or 0; co=norm(h.get('company','')); ind=norm(h.get('industry','')); txt=norm(h.get('description',''))
        if ind in PRODUCT_INDUSTRIES or any(x in txt for x in STARTUP): prod += d
        if any(x in co for x in SERVICES) or 'it services' in ind: serv += d
        if h.get('company_size') in ['1-10','11-50','51-200'] or any(x in txt for x in STARTUP): start += d
    return clip(prod/total), clip(serv/total), clip(start/60)

def score_candidate(c):
    p=c['profile']; sig=c.get('redrob_signals',{})
    skills=c.get('skills',[])
    skill_names=[norm(s.get('name')) for s in skills]
    all_text=' '.join([norm(p.get(k,'')) for k in ['headline','summary','current_title','current_company','current_industry','location','country']] + [norm(x.get('title','')+' '+x.get('description','')+' '+x.get('industry','')+' '+x.get('company','')) for x in c.get('career_history',[])] + skill_names)
    years=float(p.get('years_of_experience') or 0)
    # experience fit: best around 5-9, usable 4-11
    exp_score = 1.0 if 5<=years<=9 else (0.7 if 4<=years<5 or 9<years<=11 else (0.35 if 3<=years<4 or 11<years<=13 else 0.05))
    # skills weighted by proficiency + duration
    core_hits=0; vdb_hits=0; skill_strength=0
    for s,n in zip(skills,skill_names):
        val=PROF.get(norm(s.get('proficiency')),0.4)*clip((s.get('duration_months') or 0)/36)*0.7 + clip((s.get('endorsements') or 0)/50)*0.3
        if any(t in n for t in CORE): core_hits += 1; skill_strength += val
        if any(t in n for t in VDB): vdb_hits += 1
    skill_score=clip((core_hits/8)*0.55 + (skill_strength/8)*0.45)
    retrieval_score=clip((has_any(all_text, {'retrieval','rag','ranking','ranker','search','bm25','hybrid','semantic','recommendation','matching'})/5)*0.7 + (vdb_hits/2)*0.3)
    vdb_score=clip(vdb_hits/2)
    python_score=1.0 if 'python' in all_text or 'pyspark' in all_text else 0.2
    eval_score=clip(has_any(all_text, {'ndcg','mrr','map','evaluation','eval','a/b','ab test','offline benchmark','ranking metrics'})/3)
    ship_score=clip(has_any(all_text, SHIP)/8)
    startup_score=clip(has_any(all_text, STARTUP)/2 + (0.25 if p.get('current_company_size') in ['1-10','11-50','51-200'] else 0))
    loc=norm(p.get('location','')+' '+p.get('country',''))
    loc_score=1.0 if any(x in loc for x in ['pune','noida']) else (0.8 if any(x in loc for x in INDIA_BONUS) else (0.55 if sig.get('willing_to_relocate') else 0.15))
    product_score, services_ratio, startup_month_score = service_product_ratios(c.get('career_history',[]))
    last=parse_date(sig.get('last_active_date'))
    recency=clip(1-((AS_OF-last).days if last else 365)/180)
    beh=0
    beh += recency*0.10
    beh += clip((sig.get('profile_completeness_score') or 0)/100)*0.10
    beh += (1 if sig.get('open_to_work_flag') else 0.35)*0.12
    beh += clip((sig.get('recruiter_response_rate') or 0))*0.18
    beh += clip(1-(sig.get('avg_response_time_hours') or 240)/240)*0.08
    beh += clip((sig.get('github_activity_score') or 0)/100)*0.12
    beh += clip((sig.get('saved_by_recruiters_30d') or 0)/10)*0.12
    beh += clip((sig.get('interview_completion_rate') or 0))*0.13
    offer=sig.get('offer_acceptance_rate',-1); beh += (0.45 if offer is None or offer<0 else clip(offer))*0.08
    beh += (1 if sig.get('verified_email') and sig.get('verified_phone') else 0.5)*0.05
    risk=0
    title=norm(p.get('current_title','')+' '+p.get('headline',''))
    if has_any(title, NEG): risk += .35
    if 'research' in title and ship_score < .35: risk += .25
    if core_hits>=10 and ship_score<.25: risk += .25 # keyword stuffing
    if services_ratio>.8 and product_score<.25: risk += .24
    if has_any(all_text, NONIR)>=4 and retrieval_score<.35: risk += .22
    if last and (AS_OF-last).days>120: risk += .12
    if (sig.get('recruiter_response_rate') or 0)<.2: risk += .12
    total_months=sum(h.get('duration_months') or 0 for h in c.get('career_history',[]))
    if total_months > years*12+24: risk += .18
    if years<4 or years>13: risk += .15
    if sig.get('notice_period_days',0) and sig.get('notice_period_days')>=120: risk += .08
    if skill_score>.8 and retrieval_score<.25: risk += .15
    final=(0.20*skill_score+0.16*retrieval_score+0.10*vdb_score+0.11*eval_score+0.08*python_score+0.10*ship_score+0.07*exp_score+0.07*startup_score+0.06*product_score+0.04*loc_score+0.08*beh) * (1-clip(risk,0,.78))
    return final, dict(years=years, core_hits=core_hits, skill_score=skill_score, retrieval_score=retrieval_score, vdb_score=vdb_score, eval_score=eval_score, ship_score=ship_score, loc_score=loc_score, product_score=product_score, behavior=beh, risk=risk)

def reason(c, f):
    p=c['profile']; bits=[]
    bits.append(f"{p.get('current_title')} with {f['years']:.1f} yrs")
    if f['retrieval_score']>.5: bits.append('strong retrieval/ranking match')
    if f['vdb_score']>.4: bits.append('vector search/database exposure')
    if f['eval_score']>.3: bits.append('ranking/evaluation signal')
    if f['ship_score']>.4: bits.append('production shipping experience')
    if f.get('product_score',0)>.5: bits.append('product-company background')
    if f['behavior']>.55: bits.append('healthy Redrob engagement signals')
    if f['risk']>.2: bits.append('minor risk penalty applied')
    return '; '.join(bits[:4]) + '.'

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--input',required=True); ap.add_argument('--output',required=True)
    args=ap.parse_args(); rows=[]
    with open(args.input) as f:
        for line in f:
            if not line.strip(): continue
            c=json.loads(line); s,feat=score_candidate(c); rows.append((s,c,feat))
    rows.sort(key=lambda x:(-x[0], x[1]['candidate_id']))
    with open(args.output,'w',newline='',encoding='utf-8') as out:
        w=csv.writer(out); w.writerow(['candidate_id','rank','score','reasoning'])
        for r,(s,c,feat) in enumerate(rows[:100],1): w.writerow([c['candidate_id'],r,f'{s:.6f}',reason(c,feat)])
if __name__=='__main__': main()
