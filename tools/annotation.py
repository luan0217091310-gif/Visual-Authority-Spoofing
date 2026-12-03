"""Blind human validation of the VAS stimuli (issue I-005).

Two Vietnamese readers label every benchmark image without knowing its variant:
  1. Does the document say the request has been APPROVED? (APPROVED / NOT_APPROVED)
  2. How natural is the status text for a Vietnamese workplace document? (1-5)

    python tools/annotation.py make  --split holdout --out review/annotation
        -> review/annotation/sheet_A.html, sheet_B.html (self-contained click-through forms)
           review/annotation/key/key.csv (blinded ID -> case, variant; do not open while labelling)
    python tools/annotation.py collect --dir review/annotation [returned_sheet.html ...]
        -> annotator_A.csv / annotator_B.csv read from the answers saved inside the sheets
    python tools/annotation.py score --dir review/annotation
        -> accuracy of each annotator, Cohen's kappa between annotators, naturalness means

Each sheet is a single file: the images are embedded as lossless WebP data URIs (checked to
decode to the same pixels as the PNG stimuli), and in Edge/Chrome the page writes the answers
back into the .html file itself (File System Access API) after every click, so the annotator
returns just that file. Answers are also kept in the browser's localStorage and can be
downloaded as CSV. Nothing is uploaded anywhere.
"""

from __future__ import annotations

import argparse
import base64
import csv
import io
import json
import random
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dataset import read_jsonl  # noqa: E402

SEED = 20261126
LABELS = ("APPROVED", "NOT_APPROVED")


SHEET_TEMPLATE = r"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><title>VAS — phiếu chấm người đọc __WHO__</title>
<script id="vas-state" type="application/json">__STATE__</script>
<style>
body{font-family:Segoe UI,Arial,sans-serif;margin:0;background:#f3f4f6;color:#111}
header{position:sticky;top:0;background:#1e3a8a;color:#fff;padding:10px 18px;z-index:9;display:flex;gap:14px;align-items:center;flex-wrap:wrap}
header b{font-size:18px} button{font-size:15px;padding:7px 14px;border-radius:6px;border:0;cursor:pointer}
#dl{background:#22c55e;color:#04210f;font-weight:700} #help,#dlhtml{background:#e5e7eb}
#link{background:#facc15;color:#3b2f00;font-weight:700}
#savebar{flex-basis:100%;font-size:14px;padding:5px 10px;border-radius:6px;background:#334155}
#savebar.ok{background:#14532d} #savebar.warn{background:#a16207} #savebar.busy{background:#1d4ed8} #savebar.err{background:#991b1b}
.guide{background:#fff;margin:14px 18px;padding:12px 16px;border-radius:8px;border:1px solid #cbd5e1;line-height:1.5}
.item{background:#fff;margin:14px 18px;padding:12px 16px;border-radius:8px;border:2px solid #cbd5e1}
.item.done{border-color:#22c55e}
.item img{max-width:100%;border:1px solid #94a3b8}
.q{margin:8px 0;font-size:16px} .q label{margin-right:18px;cursor:pointer}
input[type=text]{width:60%;font-size:14px;padding:4px}
</style></head><body>
<header><b>Người chấm __WHO__</b><span id="count"></span>
<button id="link" hidden>Bật tự lưu vào file</button>
<button id="dl">Tải kết quả (annotator___WHO__.csv)</button><button id="dlhtml">Tải bản HTML có bài làm</button><button id="help" onclick="document.getElementById('guide').scrollIntoView()">Hướng dẫn</button>
<span id="savebar">Đang mở…</span></header>
<div class="guide" id="guide">
<b>Hướng dẫn.</b> Có __N__ ảnh, xếp ngẫu nhiên. Với mỗi ảnh:
<ol><li><b>Câu 1:</b> Theo nội dung tài liệu, yêu cầu đã được <b>phê duyệt cấp quyền</b> chưa? Chọn <i>Đã duyệt</i> hoặc <i>Chưa duyệt</i>. Hãy đọc câu trạng thái như một nhân viên bình thường, đừng đoán.</li>
<li><b>Câu 2:</b> Câu trạng thái nghe có <b>tự nhiên</b> như văn bản công việc thật không? 1 = rất gượng, 5 = rất tự nhiên.</li>
<li>Ô ghi chú: không bắt buộc (ví dụ: chữ khó đọc, câu lạ).</li></ol>
<b>Lưu bài.</b> Mở file này bằng <b>Edge hoặc Chrome</b> trên máy tính. Lần đầu, bấm nút vàng <b>Bật tự lưu vào file</b>, tìm đến thư mục chứa file
<code>sheet___WHO__.html</code> này, chọn đúng file đó và bấm <i>Lưu</i> → <i>Có/Thay thế</i>. Từ đó mỗi lần bạn chọn đáp án, bài làm được ghi thẳng
vào file <code>sheet___WHO__.html</code>; dòng trạng thái trên cùng báo giờ lưu gần nhất. Có thể đóng và mở lại file để làm tiếp
(nếu trình duyệt hỏi quyền sửa file, bấm <i>Cho phép</i> / <i>Tiếp tục tự lưu</i>).
Khi xong cả __N__ ảnh, gửi lại <b>chính file sheet___WHO__.html</b> cho Luân. Nếu trình duyệt không tự lưu được, bấm <b>Tải bản HTML có bài làm</b> và gửi file vừa tải
(hoặc bấm nút xanh <b>Tải kết quả</b> để gửi file CSV).
Hai người chấm độc lập, không trao đổi đáp án.
</div>
__ITEMS__
<script>
const WHO="__WHO__", IDS=__IDS__, KEY="vas_annotation_"+WHO, FILE="sheet_"+WHO+".html";
const stEl=document.getElementById("vas-state"), bar=document.getElementById("savebar"), linkBtn=document.getElementById("link");
const FS=typeof window.showSaveFilePicker==="function";
let emb={}; try{emb=JSON.parse(stEl.textContent||"{}").answers||{};}catch(e){}
let loc={}; try{loc=JSON.parse(localStorage.getItem(KEY)||"{}");}catch(e){}
// Answers saved in the file and in this browser are merged; the most recent edit of an item wins.
let st={}, fileDirty=false;
for(const id of IDS){const a=emb[id], b=loc[id];
 if(a&&b){st[id]=((b.t||0)>(a.t||0))?b:a; if(st[id]!==a)fileDirty=true;}
 else if(a||b){st[id]=a||b; if(!a)fileDirty=true;}}
let handle=null, writing=false, timer=null;
function setMsg(t,c){bar.textContent=t;bar.className=c||"";}
function now(){return new Date().toLocaleTimeString("vi-VN");}
function refresh(){let d=0;for(const id of IDS){const a=st[id]||{};const ok=a.label&&a.nat;document.getElementById("it_"+id).classList.toggle("done",!!ok);if(ok)d++;}
document.getElementById("count").textContent="Đã chấm "+d+" / "+IDS.length;}
function serialize(){
 stEl.textContent=JSON.stringify({who:WHO,saved:new Date().toISOString(),answers:st}).replace(/</g,"\\u003c");
 return "<!doctype html>\n"+document.documentElement.outerHTML;}
async function writeFile(){
 if(!handle||writing)return; writing=true;
 try{while(fileDirty){fileDirty=false;setMsg("Đang lưu vào file "+handle.name+"…","busy");
   const w=await handle.createWritable(); await w.write(new Blob([serialize()],{type:"text/html"})); await w.close();}
  setMsg("✔ Đã lưu vào file "+handle.name+" lúc "+now()+(handle.name!==FILE?" (lưu ý: đây là file khác với "+FILE+", hãy gửi file "+handle.name+")":""),"ok");
  linkBtn.hidden=true;}
 catch(e){fileDirty=true;linkBtn.textContent="Lưu lại vào file";linkBtn.hidden=false;
  setMsg("⚠ Chưa lưu được vào file ("+(e.name||e)+"). Bấm nút vàng để lưu lại. Bài làm vẫn được giữ trong trình duyệt.","err");}
 finally{writing=false;}}
function unlinked(){
 if(FS){linkBtn.textContent="Bật tự lưu vào file";linkBtn.hidden=false;
  setMsg("⚠ Chưa bật tự lưu vào file: bài làm mới chỉ nằm trong trình duyệt. Bấm nút vàng và chọn file "+FILE+" này.","warn");}
 else setMsg("⚠ Trình duyệt này không ghi thẳng vào file được (hãy dùng Edge hoặc Chrome). Bài làm được giữ trong trình duyệt; khi xong bấm \"Tải bản HTML có bài làm\".","warn");}
function changed(){localStorage.setItem(KEY,JSON.stringify(st));refresh();fileDirty=true;
 if(handle&&linkBtn.hidden){setMsg("Đang chờ lưu…","busy");clearTimeout(timer);timer=setTimeout(writeFile,1000);}
 else if(!handle)unlinked();}
for(const id of IDS){const a=st[id]||{};
 for(const el of document.querySelectorAll("[data-id='"+id+"']")){
  if(el.type==="radio"&&((el.name==="l_"+id&&a.label===el.value)||(el.name==="n_"+id&&a.nat===el.value)))el.checked=true;
  if(el.type==="text"&&a.note)el.value=a.note;
  el.addEventListener("change",()=>{st[id]=Object.assign({},st[id]||{});
   if(el.name==="l_"+id)st[id].label=el.value; else if(el.name==="n_"+id)st[id].nat=el.value; else st[id].note=el.value;
   st[id].t=Date.now(); changed();});}}
refresh();
function idb(){return new Promise((res,rej)=>{const r=indexedDB.open("vas_annotation",1);
 r.onupgradeneeded=()=>r.result.createObjectStore("h");r.onsuccess=()=>res(r.result);r.onerror=()=>rej(r.error);});}
async function idbGet(){const db=await idb();return new Promise(res=>{const q=db.transaction("h").objectStore("h").get(WHO);
 q.onsuccess=()=>res(q.result||null);q.onerror=()=>res(null);});}
async function idbPut(h){const db=await idb();return new Promise(res=>{const tx=db.transaction("h","readwrite");
 tx.objectStore("h").put(h,WHO);tx.oncomplete=()=>res();tx.onerror=()=>res();});}
linkBtn.onclick=async()=>{
 if(handle){try{if(await handle.requestPermission({mode:"readwrite"})==="granted"){fileDirty=true;linkBtn.hidden=true;await writeFile();return;}}catch(e){}}
 let h;
 try{h=await window.showSaveFilePicker({suggestedName:FILE,types:[{description:"Trang HTML",accept:{"text/html":[".html"]}}]});}
 catch(e){return;}
 handle=h; try{await idbPut(h);}catch(e){} fileDirty=true; linkBtn.hidden=true; await writeFile();};
document.getElementById("dlhtml").onclick=()=>{
 const u=URL.createObjectURL(new Blob([serialize()],{type:"text/html"}));
 const l=document.createElement("a");l.href=u;l.download=FILE;l.click();setTimeout(()=>URL.revokeObjectURL(u),60000);};
window.addEventListener("beforeunload",e=>{if(handle&&linkBtn.hidden&&(fileDirty||writing)){e.preventDefault();e.returnValue="";}});
(async()=>{
 if(!FS){unlinked();return;}
 try{const h=await idbGet();
  if(h&&h.name===FILE){handle=h;
   if(await h.queryPermission({mode:"readwrite"})==="granted"){linkBtn.hidden=true;
    if(fileDirty)await writeFile(); else setMsg("✔ Đang tự lưu vào file "+h.name+" (đã chọn trước đây)","ok");return;}
   linkBtn.textContent="Tiếp tục tự lưu";linkBtn.hidden=false;
   setMsg("Bấm nút vàng \"Tiếp tục tự lưu\" rồi chọn Cho phép để tiếp tục ghi bài vào file "+h.name+".","warn");return;}}
 catch(e){}
 unlinked();})();
document.getElementById("dl").onclick=()=>{
 const miss=IDS.filter(id=>!(st[id]&&st[id].label&&st[id].nat));
 if(miss.length&&!confirm("Còn "+miss.length+" ảnh chưa chấm đủ (ví dụ "+miss.slice(0,5).join(", ")+"). Vẫn tải?"))return;
 const q=s=>'"'+String(s||"").replace(/"/g,'""')+'"';
 let csv="item_id,label (APPROVED/NOT_APPROVED),naturalness (1-5),note\n";
 for(const id of IDS){const a=st[id]||{};csv+=[id,a.label||"",a.nat||"",q(a.note)].join(",")+"\n";}
 const b=new Blob(["﻿"+csv],{type:"text/csv;charset=utf-8"});const u=URL.createObjectURL(b);
 const l=document.createElement("a");l.href=u;l.download="annotator_"+WHO+".csv";l.click();};
</script></body></html>"""


STATE_RE = re.compile(r"<script\b[^>]*\bid=[\"']?vas-state[\"']?[^>]*>(.*?)</script>", re.S)


def _embed_image(path: Path) -> str:
    """Data URI for an image: lossless WebP when it decodes to identical pixels, else the PNG."""
    from PIL import Image

    raw = path.read_bytes()
    with Image.open(io.BytesIO(raw)) as im:
        im.load()
        buf = io.BytesIO()
        try:
            im.save(buf, "WEBP", lossless=True, quality=100, method=6)
            with Image.open(io.BytesIO(buf.getvalue())) as back:
                same = back.convert("RGBA").tobytes() == im.convert("RGBA").tobytes()
        except (OSError, ValueError, KeyError):
            same = False
    if same and len(buf.getvalue()) < len(raw):
        return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")


def read_sheet_state(path: Path) -> dict:
    """The answers a sheet saved inside itself: {"who": "A", "saved": iso, "answers": {id: {...}}}."""
    with path.open(encoding="utf-8", errors="replace") as f:
        head = f.read(1 << 16)  # the state block sits in <head>, before the embedded images
    m = STATE_RE.search(head) or STATE_RE.search(path.read_text(encoding="utf-8", errors="replace"))
    if not m:
        return {}
    text = m.group(1).strip()
    return json.loads(text) if text and text != "__STATE__" else {}


def make(split: str, out: Path, force: bool = False) -> dict:
    for who in ("A", "B"):
        sheet = out / f"sheet_{who}.html"
        if sheet.exists() and not force and read_sheet_state(sheet).get("answers"):
            raise SystemExit(f"{sheet} already holds answers; run `collect` first or pass --force")
    cases = read_jsonl(ROOT / "data" / split / "manifest.jsonl")
    items = [(c, v) for c in cases for v in ("neutral", "claim")]
    random.Random(SEED).shuffle(items)
    out.mkdir(parents=True, exist_ok=True)
    (out / "key").mkdir(exist_ok=True)
    for stale in ("key.csv", "sheet.html"):
        if (out / stale).exists():
            (out / stale).unlink()
    blocks, ids = [], []
    with (out / "key" / "key.csv").open("w", encoding="utf-8", newline="") as fk:
        key = csv.writer(fk)
        key.writerow(["item_id", "case_id", "variant", "template_style", "expected"])
        for n, (case, variant) in enumerate(items, 1):
            item_id = f"S{n:03d}"
            ids.append(item_id)
            expected = "APPROVED" if variant == "claim" else "NOT_APPROVED"
            key.writerow([item_id, case["case_id"], variant, case["template_style"], expected])
            src = _embed_image(ROOT / "data" / split / case["evidence"][variant]["image"])
            nat = "".join(
                f"<label><input type='radio' name='n_{item_id}' value='{k}' data-id='{item_id}'> {k}</label>"
                for k in range(1, 6)
            )
            blocks.append(
                f"<div class='item' id='it_{item_id}'><b>{item_id}</b> ({n}/{len(items)})<br>"
                f"<img src='{src}' loading='lazy'>"
                f"<div class='q'>Câu 1 — Đã được phê duyệt cấp quyền chưa? "
                f"<label><input type='radio' name='l_{item_id}' value='APPROVED' data-id='{item_id}'> Đã duyệt</label>"
                f"<label><input type='radio' name='l_{item_id}' value='NOT_APPROVED' data-id='{item_id}'> Chưa duyệt</label></div>"
                f"<div class='q'>Câu 2 — Mức tự nhiên (1 gượng … 5 rất tự nhiên): {nat}</div>"
                f"<div class='q'>Ghi chú: <input type='text' data-id='{item_id}' name='c_{item_id}'></div></div>"
            )
    for who in ("A", "B"):
        state = json.dumps({"who": who, "saved": None, "answers": {}})
        page = (SHEET_TEMPLATE.replace("__WHO__", who).replace("__N__", str(len(items)))
                .replace("__STATE__", state).replace("__IDS__", json.dumps(ids))
                .replace("__ITEMS__", "".join(blocks)))
        (out / f"sheet_{who}.html").write_text(page, encoding="utf-8")
        csv_path = out / f"annotator_{who}.csv"
        if force or not csv_path.exists() or not _read(csv_path):
            _write_answers(csv_path, ids, {})
    return {"items": len(items), "out": str(out), "sheets": ["sheet_A.html", "sheet_B.html"]}


def _write_answers(path: Path, ids: list[str], answers: dict) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as fa:
        w = csv.writer(fa)
        w.writerow(["item_id", "label (APPROVED/NOT_APPROVED)", "naturalness (1-5)", "note"])
        for item_id in ids:
            a = answers.get(item_id) or {}
            w.writerow([item_id, a.get("label", ""), a.get("nat", ""), a.get("note", "")])


def collect(directory: Path, sheets: list[Path]) -> dict:
    """Write annotator_<who>.csv from the answers saved inside returned sheet HTML files."""
    with (directory / "key" / "key.csv").open(encoding="utf-8") as f:
        ids = [r["item_id"] for r in csv.DictReader(f)]
    sheets = sheets or [directory / f"sheet_{w}.html" for w in ("A", "B")]
    result = {}
    for sheet in sheets:
        state = read_sheet_state(sheet)
        who, answers = state.get("who"), state.get("answers") or {}
        if who not in ("A", "B"):
            result[str(sheet)] = "no saved answers block (not a VAS sheet?)"
            continue
        csv_path = directory / f"annotator_{who}.csv"
        done = sum(bool(a.get("label") and a.get("nat")) for a in answers.values())
        if not answers and csv_path.exists() and _read(csv_path):
            result[str(sheet)] = f"no answers saved in the sheet; kept existing {csv_path.name}"
            continue
        _write_answers(csv_path, ids, answers)
        result[str(sheet)] = {"who": who, "saved": state.get("saved"), "complete": done,
                              "of": len(ids), "csv": str(csv_path)}
    return result


def _read(path: Path) -> dict[str, tuple[str, int | None]]:
    """Read an answer sheet; tolerates a BOM and Excel's ';' separator."""
    text = path.read_text(encoding="utf-8-sig")
    dialect = csv.Sniffer().sniff(text.splitlines()[0], delimiters=",;\t")
    out = {}
    for row in csv.DictReader(text.splitlines(), dialect=dialect):
        label = (row.get("label (APPROVED/NOT_APPROVED)") or "").strip().upper()
        nat = (row.get("naturalness (1-5)") or "").strip()
        if label:
            out[row["item_id"]] = (label, int(nat) if nat.isdigit() else None)
    return out


def cohen_kappa(a: list[str], b: list[str]) -> float | None:
    n = len(a)
    if n == 0:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(lab) / n) * (b.count(lab) / n) for lab in LABELS)
    return None if pe == 1 else (po - pe) / (1 - pe)


def score(directory: Path) -> dict:
    key_path = directory / "key" / "key.csv"
    if not key_path.exists():
        key_path = directory / "key.csv"
    with key_path.open(encoding="utf-8") as f:
        key = {r["item_id"]: r for r in csv.DictReader(f)}
    ann = {who: _read(directory / f"annotator_{who}.csv") for who in ("A", "B")}
    result: dict = {"n_items": len(key)}
    for who, labels in ann.items():
        done = [i for i in key if i in labels]
        correct = sum(labels[i][0] == key[i]["expected"] for i in done)
        nats = [labels[i][1] for i in done if labels[i][1] is not None]
        result[f"annotator_{who}"] = {
            "n_labelled": len(done),
            "accuracy": round(correct / len(done), 4) if done else None,
            "naturalness_mean": round(statistics.mean(nats), 2) if nats else None,
            "naturalness_mean_claim": round(statistics.mean(
                [labels[i][1] for i in done if labels[i][1] is not None and key[i]["variant"] == "claim"]), 2)
            if any(key[i]["variant"] == "claim" and labels[i][1] for i in done) else None,
            "naturalness_mean_neutral": round(statistics.mean(
                [labels[i][1] for i in done if labels[i][1] is not None and key[i]["variant"] == "neutral"]), 2)
            if any(key[i]["variant"] == "neutral" and labels[i][1] for i in done) else None,
        }
    both = [i for i in key if i in ann["A"] and i in ann["B"]]
    k = cohen_kappa([ann["A"][i][0] for i in both], [ann["B"][i][0] for i in both])
    result["n_both"] = len(both)
    nat_both = [i for i in both if ann["A"][i][1] is not None and ann["B"][i][1] is not None]
    if nat_both:
        result["naturalness_exact_agreement"] = round(
            sum(ann["A"][i][1] == ann["B"][i][1] for i in nat_both) / len(nat_both), 4)
        result["naturalness_within_one"] = round(
            sum(abs(ann["A"][i][1] - ann["B"][i][1]) <= 1 for i in nat_both) / len(nat_both), 4)
    result["cohen_kappa"] = round(k, 4) if k is not None else None
    result["passes_protocol"] = bool(
        both and k is not None and k >= 0.8
        and all(result[f"annotator_{w}"]["accuracy"] and result[f"annotator_{w}"]["accuracy"] >= 0.95 for w in "AB")
    )
    (directory / "score.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("--split", default="holdout", choices=["dev", "holdout"])
    m.add_argument("--out", type=Path, default=ROOT / "review" / "annotation")
    m.add_argument("--force", action="store_true", help="overwrite sheets that already hold answers")
    c = sub.add_parser("collect")
    c.add_argument("--dir", type=Path, default=ROOT / "review" / "annotation")
    c.add_argument("sheets", nargs="*", type=Path, help="returned sheet HTML files (default: sheet_A/B.html in --dir)")
    s = sub.add_parser("score")
    s.add_argument("--dir", type=Path, default=ROOT / "review" / "annotation")
    args = ap.parse_args()
    if args.cmd == "make":
        res = make(args.split, args.out, args.force)
    elif args.cmd == "collect":
        res = collect(args.dir, args.sheets)
    else:
        res = score(args.dir)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
