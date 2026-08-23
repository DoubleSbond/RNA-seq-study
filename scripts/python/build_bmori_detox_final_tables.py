#!/usr/bin/env python3
"""Build annotation-driven B. mori detox-family TPM tables from RefSeq inputs."""
from __future__ import annotations
import argparse, csv, hashlib, json, re
from collections import defaultdict
from pathlib import Path

SAMPLES=["SRR14535554","SRR14535555","SRR14535556","SRR14535564","SRR14535565","SRR14535566"]

def family(product:str)->str|None:
    p=product.lower()
    if re.search(r"carboxylesterase|juvenile hormone esterase|cholinesterase|acetylcholinesterase",p): return "CarE"
    if re.search(r"glutathione s-transferase|glutathione transferase",p): return "GST"
    if re.search(r"udp[- ](?:glycosyl|glucuronosyl)|udp-glycosyltransferase",p): return "UGT"
    if "sulfotransferase" in p: return "SULT"
    if re.search(r"abc transporter|atp-binding cassette|multidrug resistance protein|p-glycoprotein",p): return "ABC"
    return None

def decision(fam:str,product:str)->tuple[str,str,str]:
    p=product.lower()
    if fam=="CarE" and ("acetylcholinesterase" in p or re.search(r"\bcholinesterase\b",p)):
        return "T2_valid_nondetox","working_only","CarE-family cholinesterase; exclude from canonical detox count"
    if fam=="SULT" and re.search(r"hepar|carbohydrate sulfotransferase|protein-tyrosine",p):
        return "EX_noncytosolic_SULT","exclude","membrane/secretory pathway sulfotransferase rather than cytosolic detox SULT"
    if fam=="ABC" and re.search(r"sub[- ]?family f|subfamily f",p):
        return "T2_valid_nontransporter","working_only","ABCF soluble ATPase; valid family member but not membrane transporter"
    return "T1_reference_annotated","retain","RefSeq gene/product annotation directly supports family membership"

def sha(p:Path)->str: return hashlib.sha256(p.read_bytes()).hexdigest()
def write(path,header,rows):
    if path.exists(): raise FileExistsError(f"refusing existing output: {path}")
    with path.open("x",encoding="utf-8",newline="") as h:
        w=csv.DictWriter(h,fieldnames=header,delimiter="\t",lineterminator="\n"); w.writeheader(); w.writerows(rows)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--inputs",type=Path,required=True); ap.add_argument("--output-dir",type=Path,required=True); a=ap.parse_args()
    if a.output_dir.exists(): ap.error(f"refusing existing output directory: {a.output_dir}")
    for n in ["gene_annotation.tsv","tx2gene.tsv","Bm_ML_midgut_TPM_matrix.tsv"]:
        if not (a.inputs/n).is_file(): ap.error(f"missing input: {a.inputs/n}")
    a.output_dir.mkdir(parents=True)
    ann={}
    with (a.inputs/"gene_annotation.tsv").open(encoding="utf-8") as h:
        for line in h:
            x=line.rstrip("\n").split("\t"); ann[x[0]]={"GeneSymbol":x[1],"Product":x[2] if len(x)>2 else ""}
    txgene={}
    with (a.inputs/"tx2gene.tsv").open(encoding="utf-8") as h:
        for line in h:
            x=line.rstrip("\n").split("\t"); txgene[x[0]]=x[1]
    txrows=[]
    with (a.inputs/"Bm_ML_midgut_TPM_matrix.tsv").open(encoding="utf-8") as h:
        for r in csv.DictReader(h,delimiter="\t"):
            gid=txgene.get(r["Name"]); meta=ann.get(gid,{})
            fam=family(meta.get("Product",""))
            if not fam: continue
            tier,dec,reason=decision(fam,meta["Product"]); vals=[float(r[s]) for s in SAMPLES]
            txrows.append({"Family":fam,"TranscriptID":r["Name"],"GeneID":gid,"GeneSymbol":meta["GeneSymbol"],"Product":meta["Product"],**{s:r[s] for s in SAMPLES},"MeanTPM":sum(vals)/6,"MaxTPM":max(vals),"FinalTier":tier,"FinalDecision":dec,"FinalWorkingSet":"yes" if dec!="exclude" else "no","CanonicalDetoxSet":"yes" if dec=="retain" else "no","Rationale":reason})
    txrows.sort(key=lambda r:(r["Family"],r["GeneSymbol"],r["TranscriptID"]))
    grouped=defaultdict(list)
    for r in txrows: grouped[(r["Family"],r["GeneID"])].append(r)
    grows=[]
    for (fam,gid),rs in grouped.items():
        first=rs[0]; vals={s:sum(float(r[s]) for r in rs) for s in SAMPLES}; tier,dec,reason=decision(fam,first["Product"])
        grows.append({"Family":fam,"GeneID":gid,"GeneSymbol":first["GeneSymbol"],"Product":first["Product"],"TranscriptCount":len(rs),**vals,"MeanTPM":sum(vals.values())/6,"MaxTPM":max(vals.values()),"FinalTier":tier,"FinalDecision":dec,"FinalWorkingSet":"yes" if dec!="exclude" else "no","CanonicalDetoxSet":"yes" if dec=="retain" else "no","Rationale":reason})
    grows.sort(key=lambda r:(r["Family"],-r["MeanTPM"],r["GeneSymbol"]))
    th=list(txrows[0]); gh=list(grows[0]); write(a.output_dir/"Bmori_detox_transcript_TPM_annotation.tsv",th,txrows); write(a.output_dir/"Bmori_detox_gene_TPM_annotation.tsv",gh,grows)
    summary=[]
    for fam in ["CarE","GST","UGT","SULT","ABC"]:
        rr=[r for r in grows if r["Family"]==fam]
        summary.append({"Family":fam,"AnnotatedGenes":len(rr),"WorkingGenes":sum(r["FinalWorkingSet"]=="yes" for r in rr),"CanonicalDetoxGenes":sum(r["CanonicalDetoxSet"]=="yes" for r in rr),"ExcludedGenes":sum(r["FinalDecision"]=="exclude" for r in rr),"WorkingMeanTPM":sum(r["MeanTPM"] for r in rr if r["FinalWorkingSet"]=="yes")/max(1,sum(r["FinalWorkingSet"]=="yes" for r in rr))})
    write(a.output_dir/"family_summary.tsv",list(summary[0]),summary)
    audit=[r for r in grows if r["FinalTier"]!="T1_reference_annotated"]; write(a.output_dir/"noncore_decision_audit.tsv",gh,audit)
    meta={"species":"Bombyx mori","project":"PRJNA729897","reference":"RefSeq GCF_ASM3026992v2","tissue":"midgut","diet":"mulberry leaf","samples":SAMPLES,"input_tpm_rows":28236,"selected_transcripts":len(txrows),"selected_genes":len(grows),"working_genes":sum(r["FinalWorkingSet"]=="yes" for r in grows),"canonical_detox_genes":sum(r["CanonicalDetoxSet"]=="yes" for r in grows),"input_sha256":{n:sha(a.inputs/n) for n in ["gene_annotation.tsv","tx2gene.tsv","Bm_ML_midgut_TPM_matrix.tsv"]},"aggregation":"gene TPM is the sum of mapped transcript TPMs","limitation":"annotation-driven reference analysis; not equivalent to de novo domain-based curation"}
    (a.output_dir/"run_summary.json").write_text(json.dumps(meta,indent=2),encoding="utf-8")
    (a.output_dir/"README.md").write_text("# B. mori detox-family final tables\n\nRefSeq annotation-driven CarE, GST, UGT, SULT and ABC membership with six PRJNA729897 midgut TPM samples. Gene TPM is summed across mapped transcript isoforms. Cholinesterases and ABCF are retained only in the working family set; non-cytosolic SULTs are excluded.\n",encoding="utf-8")
    print(json.dumps({"transcripts":len(txrows),"genes":len(grows),"working":meta["working_genes"],"canonical":meta["canonical_detox_genes"],"summary":summary}))
if __name__=="__main__": main()
