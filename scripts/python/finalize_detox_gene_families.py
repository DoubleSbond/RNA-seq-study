#!/usr/bin/env python3
"""Conservatively finalize P. hoenei detox-family candidates from archived evidence."""

from __future__ import annotations

import argparse, csv, hashlib, json
from collections import Counter, defaultdict
from pathlib import Path

SAMPLES = ["Dan_mg1", "Dan_mg2", "Dan_mg3", "Mul_mg1", "Mul_mg2", "Mul_mg3"]

def yes(v): return str(v).lower() in {"true", "yes", "1"}
def f(v):
    try: return float(v)
    except (TypeError, ValueError): return 0.0
def consistent(family, text):
    t=text.lower()
    keys={"CarE":["esterase","carboxylesterase","lipase"],"GST":["glutathione s-transferase"],"UGT":["udp-glyco","udp-gluco","udp-glucurono"],"SULT":["sulfotransferase"],"ABC":["abc","atp-binding cassette","multidrug resistance"]}
    return any(k in t for k in keys[family])

def decision(r):
    fam=r["Family"]; title=r.get("SwissProtTopTitle",""); domains=r.get("DomainDescriptions",""); length=int(f(r.get("PeptideLength"))); hq=r.get("DomainClassification")=="provisional_HQ_domain"; strict=yes(r.get("ReferenceHit_E1e5_Cov40")); tri=r.get("ABCTriage","")
    if fam=="CarE": return "T1_core_canonical","retain","canonical_CarE","family-defining type-B carboxylesterase domains with HMM and strict family-reference support"
    if fam=="GST":
        if not hq: return "EX_alternative_family","exclude","noncanonical_GST_fold","domain/annotation identifies CLIC, RNA-binding, thioredoxin, glutaredoxin, prostaglandin synthase, or metaxin rather than detox GST"
        if any(k in title.lower() for k in ["ganglioside-induced","pyrimidodiazepine","elongation factor 1 epsilon"]): return "EX_alternative_family","exclude","noncanonical_GST_fold","complete GST-fold architecture but Swiss-Prot identifies a non-detox GST-fold protein"
        if length<150 or "N-terminal" not in domains: return "T2_valid_partial","retain","partial_canonical_GST","GST family evidence is valid but the representative peptide lacks a complete two-domain architecture"
        return "T1_core_canonical","retain","canonical_cytosolic_GST","complete cytosolic GST N- and C-terminal architecture without conflicting annotation"
    if fam=="UGT":
        if not hq: return "EX_alternative_family","exclude","other_glycosylation_or_transport","PF00201/IPR002213 absent and alternative glycosyltransferase, OST, transporter, or unrelated architecture identified"
        if "ecdysteroid udp-glucosyltransferase" in title.lower(): return "T3_special_origin","hold","viral_EGT_like","UGT domain is present but the strongest annotation is baculovirus ecdysteroid UDP-glucosyltransferase; contamination or horizontal transfer must be tested"
        if length<300 or not strict: return "T2_valid_partial","retain","partial_canonical_UGT","canonical UGT domain and HMM support are present, but the peptide/reference coverage indicates an incomplete gene model"
        return "T1_core_canonical","retain","canonical_insect_UGT","full-length canonical UGT architecture with strict family-reference support"
    if fam=="SULT":
        if not hq: return "EX_alternative_family","exclude","noncytosolic_sulfotransferase","protein-tyrosine or uronyl sulfotransferase architecture rather than cytosolic detox SULT"
        if "transposase" in domains.lower() or "alp1" in title.lower(): return "EX_conflicting_fusion","exclude","transposase_related_fusion","SULT domain occurs in a conflicting transposase-derived multidomain context"
        if length<200 or not strict: return "T2_valid_partial","retain","partial_cytosolic_SULT","cytosolic SULT domain is supported but the representative is incomplete"
        return "T1_core_canonical","retain","canonical_cytosolic_SULT","cytosolic SULT domain, HMM, and strict family-reference evidence agree"
    if fam=="ABC":
        if hq: return "T1_core_canonical","retain","canonical_ABC_transporter","NBD and transporter/TMD architecture are present"
        if tri=="retain_sequence_supported_ABC": return "T1_core_canonical","retain","canonical_ABC_transporter","sequence motifs and hydrophobic segments rescue a complete ABC architecture"
        if tri=="retain_historical_partial_ABC": return "T2_valid_partial","retain","partial_ABC_transporter","historical support plus partial NBD/TMD evidence; retained but flagged incomplete"
        if tri=="retain_ABC_nontransporter": return "T2_valid_nontransporter","retain","ABCF_soluble_ATPase","legitimate ABCF-family soluble ATPase; not a membrane detox transporter"
        return "EX_insufficient_fragment","exclude","ABC_fragment_only","short isolated NBD/TMD or no-domain fragment cannot support a gene-level ABC member"
    raise ValueError(f"unknown family {fam}")

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--master",type=Path,required=True); ap.add_argument("--output-dir",type=Path,required=True); a=ap.parse_args(); a.output_dir.mkdir(parents=True,exist_ok=False)
    with a.master.open(encoding="utf-8",newline="") as handle: rows=list(csv.DictReader(handle,delimiter="\t"))
    fields=list(rows[0]); extra=["Recalc_DanMean","Recalc_MulMean","Recalc_MeanTPM","FinalTier","FinalDecision","FinalMemberClass","CanonicalDetoxSet","FinalWorkingSet","SwissProtFamilyConsistent","EvidenceScore","FinalRationale"]
    out=[]
    for r in rows:
        tier,dec,cls,why=decision(r); vals=[f(r[x]) for x in SAMPLES]; sw=consistent(r["Family"],r.get("SwissProtTopTitle","")); score=(3 if r.get("DomainClassification")=="provisional_HQ_domain" else 0)+(1 if yes(r.get("ProfileHMMHit")) else 0)+(2 if yes(r.get("ReferenceHit_E1e5_Cov40")) else 0)+(2 if sw else 0)+(1 if r.get("HistoricalFinal")=="yes" else 0)+(1 if int(f(r.get("PeptideLength")))>=200 else 0)
        if tier.startswith("EX_"): score-=4
        canonical=dec=="retain" and cls!="ABCF_soluble_ATPase"
        r.update({"Recalc_DanMean":sum(vals[:3])/3,"Recalc_MulMean":sum(vals[3:])/3,"Recalc_MeanTPM":sum(vals)/6,"FinalTier":tier,"FinalDecision":dec,"FinalMemberClass":cls,"CanonicalDetoxSet":"yes" if canonical else "no","FinalWorkingSet":"yes" if dec=="retain" else "no","SwissProtFamilyConsistent":"yes" if sw else "no","EvidenceScore":score,"FinalRationale":why}); out.append(r)
    with (a.output_dir/"final_curation_master.tsv").open("w",encoding="utf-8",newline="") as fobj:
        w=csv.DictWriter(fobj,delimiter="\t",fieldnames=fields+extra); w.writeheader(); w.writerows(out)
    summary=[]
    for fam in ["CarE","GST","UGT","SULT","ABC"]:
        g=[r for r in out if r["Family"]==fam]; c=Counter(r["FinalTier"] for r in g)
        summary.append({"Family":fam,"Broad":len(g),"T1_Core":c["T1_core_canonical"],"T2_Partial":c["T2_valid_partial"],"T2_Nontransporter":c["T2_valid_nontransporter"],"T3_Special":c["T3_special_origin"],"Excluded":sum(v for k,v in c.items() if k.startswith("EX_")),"FinalWorkingSet":sum(r["FinalWorkingSet"]=="yes" for r in g),"CanonicalDetoxSet":sum(r["CanonicalDetoxSet"]=="yes" for r in g)})
    with (a.output_dir/"family_final_summary.tsv").open("w",encoding="utf-8",newline="") as fobj:
        w=csv.DictWriter(fobj,delimiter="\t",fieldnames=list(summary[0])); w.writeheader(); w.writerows(summary)
    for fam in ["CarE","GST","UGT","SULT","ABC"]:
        for label,key in [("canonical_ids","CanonicalDetoxSet"),("working_ids","FinalWorkingSet")]:
            (a.output_dir/f"{fam}_{label}.txt").write_text("".join(r["GeneID"]+"\n" for r in out if r["Family"]==fam and r[key]=="yes"),encoding="utf-8")
    audit=[r for r in out if r["FinalTier"]!="T1_core_canonical"]
    audit_fields=["Family","GeneID","HistoricalFinal","PeptideLength","DomainClassification","DomainDescriptions","ProfileHMMHit","ReferenceHit_E1e5_Cov40","SwissProtTopTitle","SecondPassRecommendation","ABCTriage","FinalTier","FinalDecision","FinalMemberClass","EvidenceScore","FinalRationale"]
    with (a.output_dir/"noncore_decision_audit.tsv").open("w",encoding="utf-8",newline="") as fobj:
        w=csv.DictWriter(fobj,delimiter="\t",fieldnames=audit_fields,extrasaction="ignore"); w.writeheader(); w.writerows(audit)
    rules=[
      ["T1_core_canonical","Retain in canonical family set","Family-defining architecture plus concordant sequence/homology; no major functional conflict"],
      ["T2_valid_partial","Retain with incomplete flag","Correct family evidence but partial protein/gene model"],
      ["T2_valid_nontransporter","Retain in working family, exclude from transporter/detox count","Legitimate ABCF soluble ATPase"],
      ["T3_special_origin","Hold outside host canonical set","Baculovirus EGT-like UGT; test contamination/HGT"],
      ["EX_alternative_family","Exclude","Alternative protein family explains the hit"],
      ["EX_conflicting_fusion","Exclude","Conflicting multidomain/transposase-derived architecture"],
      ["EX_insufficient_fragment","Exclude from gene-level family","Short isolated domain fragment; may represent assembly debris"],
    ]
    with (a.output_dir/"decision_rules.tsv").open("w",encoding="utf-8",newline="") as fobj:
        w=csv.writer(fobj,delimiter="\t"); w.writerow(["Tier","Action","Definition"]); w.writerows(rules)
    src_hash=hashlib.sha256(a.master.read_bytes()).hexdigest()
    meta={"input":str(a.master),"input_sha256":src_hash,"input_rows":len(rows),"output_rows":len(out),"family_summary":summary,"tier_counts":dict(Counter(r["FinalTier"] for r in out)),"working_set_count":sum(r["FinalWorkingSet"]=="yes" for r in out),"canonical_detox_count":sum(r["CanonicalDetoxSet"]=="yes" for r in out),"note":"Conservative evidence-based curation; final nomenclature and orthology naming remain separate tasks."}
    (a.output_dir/"run_summary.json").write_text(json.dumps(meta,indent=2),encoding="utf-8")

if __name__=="__main__": main()
