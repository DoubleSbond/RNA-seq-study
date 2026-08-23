import csv, subprocess, sys
from pathlib import Path

def test_final_curation_expected_counts(tmp_path):
    repo=Path(__file__).resolve().parents[1]
    master=repo/"results_manifest/gene_family_runs/20260822_tpm_annotation_master/detox_gene_tpm_annotation_master.tsv"
    out=tmp_path/"curation_v2"
    subprocess.run([sys.executable,str(repo/"scripts/python/finalize_detox_gene_families.py"),"--master",str(master),"--output-dir",str(out)],check=True)
    with (out/"family_final_summary.tsv").open() as f: rows={r["Family"]:r for r in csv.DictReader(f,delimiter="\t")}
    assert sum(int(r["Broad"]) for r in rows.values())==136
    assert sum(int(r["FinalWorkingSet"]) for r in rows.values())==95
    assert sum(int(r["CanonicalDetoxSet"]) for r in rows.values())==94
    assert rows["UGT"]["T3_Special"]=="3"
    assert rows["ABC"]["FinalWorkingSet"]=="35"
