import json, urllib.request, urllib.parse, time
base="https://api.openalex.org/works"
def get(params):
    u=base+"?"+urllib.parse.urlencode(params)
    for i in range(6):
        try: return json.load(urllib.request.urlopen(u,timeout=60))
        except Exception as e: print("retry",e, getattr(e,"read",lambda:b"")()[:200]); time.sleep(5*(i+1))
SEL="id,doi,title,publication_date,cited_by_count,type,primary_location,ids,abstract_inverted_index,authorships,locations"
seen={x["id"]:x for x in json.load(open("cands.json"))}
def pull(filt,label):
    page=1; n=0
    while True:
        d=get({"filter":filt,"per-page":"200","page":str(page),"select":SEL})
        for w in d["results"]: seen.setdefault(w["id"],w); seen[w["id"]].update(w); n+=1
        if len(d["results"])<200: break
        page+=1; time.sleep(1)
    print(label,n)
# A: bench-like title + agent & bio terms in abstract
pull("title.search:benchmark OR bench OR arena OR gym OR \"evaluation suite\",title_and_abstract.search:(agent OR agents OR agentic) AND (biomedical OR bioinformatics OR clinical OR medical OR genomic OR genomics OR biology OR biological OR omics OR drug OR protein OR singlecell OR EHR OR healthcare),from_publication_date:2023-01-01","A")
# B: named benchmarks
names=["BixBench","LAB-Bench","GenoTEX","BaisBench","BioStudyBench","BioDSBench","BioCoder","ScienceAgentBench","MedAgentsBench","EHRAgent","AgentMD","CRAB clinical","BioProBench","SpatialBench","CellAgent","scBench","BioAgentBench","DSBench biomedical","TxAgent","Biomni-Eval1","HealthBench","MedHELM","ClinicBench","MedJourney","BioPlanner"]
for nm in names:
    d=get({"filter":f"title.search:\"{nm}\",from_publication_date:2023-01-01","per-page":"25","select":SEL})
    for w in d["results"]: seen.setdefault(w["id"],w); seen[w["id"]].update(w); seen[w["id"]]["_named"]=nm
    print(nm,d["meta"]["count"]); time.sleep(1)
json.dump(list(seen.values()),open("cands2.json","w")); print(len(seen))
