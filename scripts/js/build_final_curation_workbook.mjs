import fs from "node:fs/promises";
import path from "node:path";
import { Workbook, SpreadsheetFile } from "@oai/artifact-tool";

const repo = process.argv[2];
const outFile = process.argv[3];
if (!repo || !outFile) throw new Error("usage: node build_final_curation_workbook.mjs <repo> <output.xlsx>");
const runDir = path.join(repo, "results_manifest", "gene_family_runs", "20260823_final_curation_v2");

function parseTsv(text) {
  const lines = text.replace(/\r/g, "").trimEnd().split("\n");
  const header = lines[0].split("\t");
  return lines.slice(1).filter(Boolean).map(line => Object.fromEntries(line.split("\t").map((v, i) => [header[i], v])));
}
const master = parseTsv(await fs.readFile(path.join(runDir, "final_curation_master.tsv"), "utf8"));
const audit = parseTsv(await fs.readFile(path.join(runDir, "noncore_decision_audit.tsv"), "utf8"));
const rules = parseTsv(await fs.readFile(path.join(runDir, "decision_rules.tsv"), "utf8"));
const summary = parseTsv(await fs.readFile(path.join(runDir, "family_final_summary.tsv"), "utf8"));
const runSummary = JSON.parse(await fs.readFile(path.join(runDir, "run_summary.json"), "utf8"));

const wb = Workbook.create();
const sheets = ["Summary", "Final_Master", "Working_Set", "Excluded_and_Hold", "Noncore_Audit", "Rules_Methods"];
for (const name of sheets) wb.worksheets.add(name);
const navy = "#16324F", teal = "#0F766E", pale = "#EAF4F4", gold = "#D99B28", red = "#B54747", grey = "#667085";

function title(sheet, text, subtitle, endCol = "H") {
  sheet.showGridLines = false;
  sheet.getRange(`A1:${endCol}1`).merge();
  sheet.getRange("A1").values = [[text]];
  sheet.getRange(`A1:${endCol}1`).format = {fill: navy, font: {bold: true, color: "#FFFFFF", size: 16}, rowHeight: 28};
  sheet.getRange(`A2:${endCol}2`).merge();
  sheet.getRange("A2").values = [[subtitle]];
  sheet.getRange(`A2:${endCol}2`).format = {fill: "#DDE8F0", font: {color: "#344054", italic: true}, wrapText: true, rowHeight: 30};
}
function header(range) {
  range.format = {fill: teal, font: {bold: true, color: "#FFFFFF"}, wrapText: true, verticalAlignment: "center", borders: {preset: "outside", style: "thin", color: "#9CA3AF"}};
}
function asNumber(v) { const n = Number(v); return Number.isFinite(n) ? n : null; }

const s = wb.worksheets.getItem("Summary");
title(s, "P. hoenei detoxification gene-family final curation", "Evidence-tiered refinement of CarE, GST, UGT, SULT and ABC candidates; generated 2026-08-23.", "N");
s.getRange("A4:D4").values = [["Broad candidates", "Final working set", "Canonical detox set", "Excluded / held"]];
header(s.getRange("A4:D4"));
s.getRange("A5:D5").values = [[master.length, master.filter(r=>r.FinalWorkingSet==="yes").length, master.filter(r=>r.CanonicalDetoxSet==="yes").length, master.filter(r=>r.FinalWorkingSet!=="yes").length]];
s.getRange("A5:D5").format = {fill: pale, font: {bold: true, color: navy, size: 15}, horizontalAlignment: "center", numberFormat: "0"};
const sumHeaders = Object.keys(summary[0]);
s.getRangeByIndexes(7,0,1,sumHeaders.length).values = [sumHeaders];
header(s.getRangeByIndexes(7,0,1,sumHeaders.length));
s.getRangeByIndexes(8,0,summary.length,sumHeaders.length).values = summary.map(r=>sumHeaders.map(h=>asNumber(r[h]) ?? r[h]));
s.getRangeByIndexes(8,1,summary.length,sumHeaders.length-1).format.numberFormat = "0";
s.getRange("A15:E15").values = [["Family", "T1 core", "T2 retained", "T3 special", "Excluded"]];
header(s.getRange("A15:E15"));
const fams = ["CarE","GST","UGT","SULT","ABC"];
s.getRange("A16:E20").formulas = fams.map((f,i)=>[
  `=A${9+i}`, `=C${9+i}`, `=D${9+i}+E${9+i}`, `=F${9+i}`, `=G${9+i}`
]);
const chart = s.charts.add("bar", s.getRange("A15:E20"));
chart.title = "Broad candidates resolve into evidence tiers";
chart.hasLegend = true;
chart.xAxis = {axisType: "textAxis"};
chart.yAxis = {numberFormatCode: "0"};
chart.setPosition("G4", "N20");
s.getRange("A22:N24").merge();
s.getRange("A22").values = [["Interpretation: the final working set contains biologically valid family members, including incomplete models and ABCF. The canonical detox set excludes ABCF and the three baculovirus EGT-like UGT candidates. T3 candidates remain preserved for contamination/HGT follow-up rather than being discarded."]];
s.getRange("A22:N24").format = {fill: "#FFF7E6", font: {color: "#7A4D00"}, wrapText: true, borders: {preset:"outside",style:"thin",color:gold}};
s.getRange("A:N").format.columnWidth = 14;
s.getRange("A:A").format.columnWidth = 18;

const cols = ["Family","GeneID","HistoricalFinal","RepresentativePeptide","PeptideLength","Dan_mg1","Dan_mg2","Dan_mg3","Mul_mg1","Mul_mg2","Mul_mg3","DanMean_formula","MulMean_formula","MeanTPM_formula","Delta_formula","log2FC_formula","DomainClassification","DomainDescriptions","ProfileHMMHit","ReferenceHit_E1e5_Cov40","BestFamilyReference","BestFamilyReferenceIdentity","BestFamilyReferenceQcov","SwissProtTopTitle","PROSITE_Pruned_Count","PROSITE_Full_Count","FinalTier","FinalDecision","FinalMemberClass","CanonicalDetoxSet","FinalWorkingSet","SwissProtFamilyConsistent","EvidenceScore","FinalRationale"];
function masterRows(rows) {
  return rows.map((r, idx) => {
    const excelRow = idx + 5;
    const values = cols.map(c => r[c] ?? "");
    values[11] = `=AVERAGE(F${excelRow}:H${excelRow})`;
    values[12] = `=AVERAGE(I${excelRow}:K${excelRow})`;
    values[13] = `=AVERAGE(F${excelRow}:K${excelRow})`;
    values[14] = `=M${excelRow}-L${excelRow}`;
    values[15] = `=LOG((M${excelRow}+0.01)/(L${excelRow}+0.01),2)`;
    return values;
  });
}
function writeDataSheet(name, rows, subtitle) {
  const sh = wb.worksheets.getItem(name);
  title(sh, name.replaceAll("_", " "), subtitle, "AH");
  sh.getRangeByIndexes(3,0,1,cols.length).values = [cols];
  header(sh.getRangeByIndexes(3,0,1,cols.length));
  const matrix = masterRows(rows);
  const valueIdx = cols.map((_,i)=>i).filter(i=>i<11 || i>15);
  for (let ri=0; ri<matrix.length; ri++) {
    const rowNum = ri+4;
    for (const ci of valueIdx) sh.getCell(rowNum,ci).values = [[matrix[ri][ci]]];
    for (let ci=11; ci<=15; ci++) sh.getCell(rowNum,ci).formulas = [[matrix[ri][ci]]];
  }
  const end = rows.length+4;
  sh.getRange(`E5:E${end}`).format.numberFormat = "0";
  sh.getRange(`F5:P${end}`).format.numberFormat = "0.000";
  sh.getRange(`V5:W${end}`).format.numberFormat = "0.0";
  sh.getRange(`Y5:Z${end}`).format.numberFormat = "0";
  sh.getRange(`AG5:AG${end}`).format.numberFormat = "0";
  sh.getRange(`A4:AH${end}`).format.borders = {insideHorizontal:{style:"thin",color:"#E5E7EB"}};
  sh.getRange(`AA5:AA${end}`).conditionalFormats.add("containsText", {text:"T1",format:{fill:"#DDF3E4",font:{color:"#176B3A"}}});
  sh.getRange(`AA5:AA${end}`).conditionalFormats.add("containsText", {text:"EX_",format:{fill:"#FDE8E8",font:{color:red}}});
  sh.getRange(`AA5:AA${end}`).conditionalFormats.add("containsText", {text:"T3",format:{fill:"#FFF1CC",font:{color:"#8A5A00"}}});
  sh.freezePanes.freezeRows(4); sh.freezePanes.freezeColumns(2);
  sh.getRange("A:AH").format.columnWidth = 12;
  sh.getRange("B:B").format.columnWidth = 27; sh.getRange("D:D").format.columnWidth = 31;
  sh.getRange("R:R").format.columnWidth = 30; sh.getRange("U:U").format.columnWidth = 26;
  sh.getRange("X:X").format.columnWidth = 48; sh.getRange("AH:AH").format.columnWidth = 62;
  sh.getRange(`A4:AH${end}`).format.wrapText = false;
  sh.getRange(`AH5:AH${end}`).format.wrapText = true;
}
writeDataSheet("Final_Master", master, "All 136 broad candidates. Expression summaries are live formulas derived from the six TPM samples.");
writeDataSheet("Working_Set", master.filter(r=>r.FinalWorkingSet==="yes"), "95 retained working members: T1 core plus valid T2 partial/non-transporter members.");
writeDataSheet("Excluded_and_Hold", master.filter(r=>r.FinalWorkingSet!=="yes"), "38 exclusions plus 3 special-origin UGT candidates preserved for follow-up.");

const a = wb.worksheets.getItem("Noncore_Audit");
title(a, "Non-core decision audit", "Every non-T1 candidate and the evidence-based reason for its disposition.", "P");
const ah = Object.keys(audit[0]);
a.getRangeByIndexes(3,0,1,ah.length).values=[ah]; header(a.getRangeByIndexes(3,0,1,ah.length));
a.getRangeByIndexes(4,0,audit.length,ah.length).values=audit.map(r=>ah.map(h=>asNumber(r[h])??r[h]));
a.freezePanes.freezeRows(4); a.freezePanes.freezeColumns(2); a.getRange("A:P").format.columnWidth=16;
a.getRange("B:B").format.columnWidth=27; a.getRange("I:I").format.columnWidth=48; a.getRange("P:P").format.columnWidth=65;
a.getRange(`A4:P${audit.length+4}`).format.wrapText=true;

const m = wb.worksheets.getItem("Rules_Methods");
title(m, "Rules and methods", "Decision logic, provenance and interpretation constraints for reproducibility.", "H");
m.getRange("A4:C4").values=[["Tier","Action","Definition"]]; header(m.getRange("A4:C4"));
m.getRangeByIndexes(4,0,rules.length,3).values=rules.map(r=>[r.Tier,r.Action,r.Definition]);
m.getRange("A11:B11").values=[["Item","Value"]]; header(m.getRange("A11:B11"));
const methods = [
  ["Input table", "detox_gene_tpm_annotation_master.tsv"],
  ["Input SHA256", runSummary.input_sha256],
  ["Selection unit", "Trinity gene; one representative peptide retained for evidence review"],
  ["Expression", "Six TPM values (Dan_mg1-3, Mul_mg1-3); means and log2 ratio recalculated in workbook"],
  ["Canonical definition", "T1 core plus T2 valid partial; excludes ABCF and special-origin EGT-like UGT"],
  ["Working definition", "T1 plus all T2; includes ABCF as a valid family member"],
  ["Special-origin policy", "Viral EGT-like UGTs are preserved in T3 for contamination/HGT review"],
  ["Naming scope", "Functional class labels are provisional; official subfamily naming requires phylogenetic/orthology analysis"],
  ["Zero handling", "log2(Mul/Dan) uses a 0.01 TPM pseudocount only for display"],
  ["Generated", "2026-08-23 Asia/Tokyo"]
];
m.getRangeByIndexes(11,0,methods.length,2).values=methods;
m.getRange("A:A").format.columnWidth=26; m.getRange("B:B").format.columnWidth=92; m.getRange("C:C").format.columnWidth=105;
m.getRange("A4:C25").format.wrapText=true; m.freezePanes.freezeRows(4);

for (const sh of [s,a,m]) sh.getUsedRange().format.verticalAlignment = "center";
await fs.mkdir(path.dirname(outFile), {recursive:true});
const xlsx = await SpreadsheetFile.exportXlsx(wb);
await xlsx.save(outFile);
const previewDir = path.join(path.dirname(outFile), "P_hoenei_detox_final_curation_20260823_v1_previews");
await fs.mkdir(previewDir, {recursive:true});
for (const name of sheets) {
  const png = await wb.render({sheetName:name, autoCrop:"all", scale:0.8, format:"png"});
  await fs.writeFile(path.join(previewDir, `${name}.png`), new Uint8Array(await png.arrayBuffer()));
}
const checks = await wb.inspect({kind:"workbook,sheet,formula,drawing", maxChars:8000, options:{maxResults:100}});
await fs.writeFile(path.join(previewDir,"inspection.json"), JSON.stringify(checks,null,2));
console.log(JSON.stringify({outFile, sheets, rows:master.length, working:master.filter(r=>r.FinalWorkingSet==="yes").length, canonical:master.filter(r=>r.CanonicalDetoxSet==="yes").length}));
