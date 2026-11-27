import json, re, collections, csv
W=json.load(open("cands3.json"))
def ab(w):
    a=w.get("abstract_inverted_index")
    if not a: return ""
    return " ".join(k for p,k in sorted((p,k) for k,v in a.items() for p in v))
KEEP_TYPES={"article","preprint","conference-paper","book-chapter","dissertation"}
BENCH=re.compile(r"bench|arena|\bgym\b|evaluation suite|sandbox|environment|testbed",re.I)
AGENT=re.compile(r"\bagent|agentic|tool[- ]us|autonomous",re.I)
BIO=re.compile(r"biomed|bioinform|clinic|medic|genom|biolog|omics|single[- ]cell|drug|protein|\bEHR\b|health|patient|pathol|radiol|molecul|chemi|cell",re.I)
INTRO=re.compile(r"\b(we|this (paper|work|study)|here,? we)\s+(introduce|present|propose|release|develop|construct|build|curate|create)",re.I)
JUNK=re.compile(r"bench[- ]to[- ]bed|bedside[- ]to[- ]bench|from (the )?bench|imaging agent|theranostic|PET|microrobot|swarm|nanorobot|STARLI|Flagship|Review of:|anticonvulsant|anti-infective|pre-analytical",re.I)
def domain(t):
    t=t.lower()
    if re.search(r"bioinform|genom|omics|single[- ]cell|protein|biolog|cell|molec|sequenc|spatial|computational bio|wet[- ]lab|laboratory|lab-bench|crispr|pathogen",t): d="biology/bioinformatics"
    elif re.search(r"drug|chemi|pharma|molecul|virtual screening|discovery",t): d="drug/chemistry"
    elif re.search(r"clinic|medic|patient|ehr|health|hospital|diagnos|radiol|patholog|surg|oncol|icd|fhir|nurs|doctor|physician|consult",t): d="clinical/medical"
    else: d="other biomedical"
    return d
KW={x["id"] for x in json.load(open("cands2.json"))}
rows=[]
for w in W:
    t=w.get("title") or ""; a=ab(w); txt=t+" "+a
    if w.get("type") not in KEEP_TYPES or JUNK.search(t): continue
    named=w.get("_named")
    if named and named.lower().replace(" clinical","") not in t.lower(): named=None
    if not BENCH.search(t): continue
    if not AGENT.search(txt) and not named: continue
    if not re.search(r"\bLLM|language model|\bAI\b|artificial intelligence|GPT|foundation model",txt,re.I): continue
    nbio=len(BIO.findall(a))
    if not (BIO.search(t) or nbio>=3): continue
    nag=len(AGENT.findall(txt))
    scope="core" if (AGENT.search(t) or nag>=3) else "borderline"
    src=((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
    inst=set(); ind=False
    for au in w.get("authorships") or []:
        for i in au.get("institutions") or []:
            inst.add(i.get("display_name")); 
            if i.get("type")=="company": ind=True
    first_inst=""
    if w.get("authorships"):
        fi=w["authorships"][0].get("institutions") or []
        first_inst=fi[0]["display_name"] if fi else ""
    gh=re.search(r"github\.com/[\w\-\.]+/[\w\-\.]+",a)
    rows.append(dict(id=w["id"].split("/")[-1],title=t.strip(),date=w.get("publication_date"),type=w.get("type"),venue=src,
        cites=w.get("cited_by_count",0),doi=w.get("doi") or "",domain=domain(t+" "+a[:600]),
        new_benchmark="likely" if INTRO.search(a) and BENCH.search(t) else ("named" if named else "unclear"),
        industry_author="yes" if ind else "no",first_inst=first_inst,n_authors=len(w.get("authorships") or []),
        github=gh.group(0) if gh else "", has_abstract=bool(a), scope=scope, found_via="snowball" if (w.get("_cites_seed") and w["id"] not in KW) else "keyword"))
# dedupe by normalized title prefix
def key(t): return re.sub(r"[^a-z0-9]","",t.lower())[:45]
g=collections.defaultdict(list)
for r in rows: g[key(r["title"])].append(r)
out=[]
for k,rs in g.items():
    rs.sort(key=lambda r:-r["cites"])
    best=dict(rs[0]); best["first_date"]=min(r["date"] for r in rs)
    best["versions"]=len(rs); best["all_ids"]=";".join(r["id"] for r in rs)
    best["total_cites"]=sum(r["cites"] for r in rs)
    best["found_via"]="keyword" if any(r["found_via"]=="keyword" for r in rs) else "snowball"
    for r in rs:
        if r["github"] and not best["github"]: best["github"]=r["github"]
    out.append(best)
out.sort(key=lambda r:-r["total_cites"])
json.dump(out,open("sample.json","w"),indent=1)
print(len(rows),"rows ->",len(out),"unique")
print(collections.Counter(r["domain"] for r in out))
print(collections.Counter(r["new_benchmark"] for r in out)); print(collections.Counter(r["scope"] for r in out))
print(collections.Counter(r["first_date"][:4] for r in out))
for r in out[:80]: print(r["total_cites"],r["first_date"],r["domain"][:8],r["new_benchmark"],"|",r["title"][:95])
