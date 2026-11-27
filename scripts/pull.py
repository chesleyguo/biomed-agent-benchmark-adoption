import json, urllib.request, urllib.parse, time
base="https://api.openalex.org/works"
queries=[
 "(agent OR agents OR agentic) AND (benchmark OR bench) AND (biomedical OR bioinformatics OR clinical OR medical OR genomics OR biology OR omics OR drug)",
]
seen={}
for q in queries:
    cursor="*"
    while cursor:
        params={"filter":f"title.search:{q},from_publication_date:2023-01-01","per-page":"200","cursor":cursor,
                "select":"id,doi,title,publication_date,cited_by_count,type,primary_location,ids,counts_by_year","mailto":"x@example.com"}
        url=base+"?"+urllib.parse.urlencode(params)
        d=json.load(urllib.request.urlopen(url,timeout=60))
        for w in d["results"]: seen[w["id"]]=w
        cursor=d["meta"].get("next_cursor")
        if not d["results"]: break
        time.sleep(0.2)
    print(q, d["meta"]["count"])
json.dump(list(seen.values()),open("cands.json","w"))
print(len(seen))
