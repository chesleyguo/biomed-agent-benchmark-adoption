import json, urllib.request, urllib.parse, time
SEL="id,doi,title,publication_date,cited_by_count,type,primary_location,ids,abstract_inverted_index,authorships"
def get(params):
    u="https://api.openalex.org/works?"+urllib.parse.urlencode(params)
    for i in range(6):
        try: return json.load(urllib.request.urlopen(u,timeout=60))
        except Exception as e: print("retry",e); time.sleep(5*(i+1))
cands={x["id"]:x for x in json.load(open("cands2.json"))}
# add BixBench original
d=json.load(urllib.request.urlopen("https://api.openalex.org/works/W6948174282?select="+SEL)); d["_named"]="BixBench"; cands[d["id"]]=d
o=json.load(open("sample.json"))
seeds=[r["all_ids"].split(";")[0] for r in o if r["scope"]=="core" and r["new_benchmark"]!="unclear" and r["total_cites"]>=15]+["W6948174282"]
print(len(seeds),"seeds")
added=0
for s in seeds:
    page=1
    while True:
        d=get({"filter":f"cites:{s}","per-page":"200","page":str(page),"select":SEL})
        if not d: break
        for w in d["results"]:
            if w["id"] not in cands: cands[w["id"]]=w; added+=1
            cands[w["id"]].setdefault("_cites_seed",[]); 
            if s not in cands[w["id"]]["_cites_seed"]: cands[w["id"]]["_cites_seed"].append(s)
        if len(d["results"])<200: break
        page+=1; time.sleep(1)
    time.sleep(1)
print("added",added,"total",len(cands))
json.dump(list(cands.values()),open("cands3.json","w"))
