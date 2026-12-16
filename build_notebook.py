"""Rebuild the uploadable notebook from the source tree. No scan or weights embedded."""

import base64, hashlib, json, pprint, textwrap, zlib
from pathlib import Path
import nbformat as nb
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell

ROOT = Path(__file__).resolve().parent
book = new_notebook(
    metadata={
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "colab": {"name": "Historical_Document_AI_Colab.ipynb", "provenance": []},
        "accelerator": "GPU",
    }
)


def add(cell):
    cell.id = f"hda-{len(book.cells):02}"
    book.cells.append(cell)


def md(s):
    add(new_markdown_cell(textwrap.dedent(s).strip()))


def code(s, hide=False):
    s = textwrap.dedent(s).strip()
    compile(s, "notebook", "exec")
    add(
        new_code_cell(
            s,
            metadata={"cellView": "form", "jupyter": {"source_hidden": True}}
            if hide
            else {},
        )
    )


files = [
    *sorted(ROOT.glob("src/*.py")),
    *sorted(ROOT.glob("tests/*.py")),
    *(
        ROOT / f
        for f in [
            "bootstrap.py",
            "src/DATA_DICTIONARY.md",
            "config/default.json",
            "config/linux-cpu.txt",
            "config/linux-cuda.txt",
            "config/development_hashes.json",
            "requirements.txt",
            "NOTES.md",
            "TESTING.md",
            "README.md",
        ]
    ),
]
bundle = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf8") for p in files}
payload = json.dumps(bundle, ensure_ascii=False).encode()
packed = base64.b64encode(zlib.compress(payload, 9)).decode()
default = json.loads(bundle["config/default.json"])

md("""
# 1 · Historical Document AI

Turn historical English book and catalog scans into structured text, tables, price lists, illustrations, symbols and evidence for review. **Run sections 2 through 6 for a complete delivery.** Later galleries and evaluation are optional. Run all also works.

1. Upload this notebook alone. Put JPG, JPEG, PNG or WEBP files directly in `/content/drive/MyDrive/book_image/`. No subfolder search or image count is needed.
2. Select a GPU runtime such as T4 if available, or CPU. Set the paths in section 2. **Full is the default.** For a trial set `mode` to `'sample'` and keep `sample_limit` at 2. Return to `'full'` for every image.
3. Run setup and verification. Authorize Google Drive in section 5. Run section 6 once. Keep a single writer per workspace. Check the selected count before the first page.
4. Open `outputs/extraction_summary.json` and `outputs/extracted_pages.jsonl` inside `My Drive/Historical_Document_AI` or your chosen workspace. Check `outputs/review_required.jsonl` against the scans. A completed page can still contain OCR mistakes.
5. After a disconnect, reconnect and rerun 2–6 with identical settings, `resume=True` and `force=False`. The isolated runtime can be rebuilt. Drive keeps checkpoints. To refresh **only** the saved exports, run 2–5 then `launch(config, 'export')` in a new cell and stop there.

**Troubleshooting.** For missing files check the Drive account, mount, spelling and direct file extensions. For downloads check internet and free space. For CUDA errors select CPU, set `device` to `'cpu'` and rerun from 2. Check `logs/processing.log` and page errors for damaged scans or partial results. Keep the workspace and rerun after fixing the cause. Local notebook checks do not verify hosted Colab, Drive or GPU execution.
""")
md("""
## 2 · User configuration — edit only this cell

**Required each session.** Run to print mode and input. Leave `input_dir` as `None` for the first supported folder in My Drive (`book_image`, then `book_images`) or use `'/content/drive/MyDrive/book_image/'`. Leave `output_dir` at `'/content/drive/MyDrive/Historical_Document_AI/'` or choose a dedicated Drive folder. Use Python `True`, `False`, `None` for JSON true, false, null. Keep the other settings unless testing. The reference below uses JSON defaults. Windows overrides apply only to the batch files.
""")
code(
    "config = "
    + pprint.pformat(default, sort_dicts=False, width=95)
    + "\nconfig['output_dir'] = config.get('output_dir') or "
    + repr(default["output_dir"])
    + "\nprint(config['mode'], config['input_dir'] or 'Drive auto-discovery')"
)
reference = (
    bundle["README.md"]
    .split("<!-- config-start -->", 1)[1]
    .split("<!-- config-end -->", 1)[0]
)
md(
    "<details><summary>Configuration reference for all settings</summary>\n\n"
    + reference.strip()
    + "\n\n</details>"
)
md("""
## 3 · Environment setup
**Required after every restart. No edits.** Expect the file count and runtime directory. The collapsed cell contains the complete project as a compressed UTF-8 archive. It verifies the checksum and writes readable files to the runtime. The notebook starts Python 3.12 workers in isolated environments, leaving the kernel packages untouched. A matching installation is reused. For a disconnected session or a Colab request to restart, reconnect and run from section 2. Drive checkpoints persist.
""")
code(
    """#@title Unpack the embedded Python source and documentation
import base64, hashlib, json, os, shutil, subprocess, sys, zlib
from pathlib import Path
COLAB = 'google.colab' in sys.modules or 'COLAB_RELEASE_TAG' in os.environ
if not COLAB:
    try:
        import google.colab
        COLAB = True
    except ImportError:
        COLAB = False
WORK = Path('/content/hda_project') if COLAB else Path.cwd() / '.local/notebook_project'
WORK.mkdir(exist_ok=True, parents=True)
payload = zlib.decompress(base64.b64decode(
"""
    + "\n".join("    " + repr(packed[i : i + 100]) for i in range(0, len(packed), 100))
    + "\n))\nif hashlib.sha256(payload).hexdigest() != "
    + repr(hashlib.sha256(payload).hexdigest())
    + ": raise ValueError('Damaged notebook archive')"
    + """
sources = json.loads(payload)
for name, data in sources.items():
    path = WORK / name
    if not path.resolve().is_relative_to(WORK.resolve()): raise ValueError(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data.encode('utf8'))
print(len(sources), 'files ready in', WORK)
""",
    True,
)
md("""
### Install the worker
**Required each session. No edits.** Expect an isolated Python path. Allow time for downloads. If Colab asks for a restart, reconnect and rerun from section 2.
""")
code("""
import runpy
if COLAB:
    PY = runpy.run_path(str(WORK / 'bootstrap.py'))['setup'](config)
else:
    # For local development, install the CPU requirements in this interpreter.
    PY = Path(sys.executable)
    if config['input_dir'] is None: config['input_dir'] = str(Path.cwd() / 'data_sample')
    if config['output_dir'].startswith('/content/'): config['output_dir'] = str(Path.cwd() / 'runs/notebook')
print(PY)
""")
md("""
## 4 · Environment verification
**Required each session. No edits.** Expect Python, selected device and package versions. The worker imports the modern Paddle interfaces, tests a tensor operation and collects device, CUDA, driver and package information. If verification fails, inspect the traceback before continuing. The normal run saves an environment report on Drive.
""")
code("""
def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf8'))
def launch(settings, command='run', *args):
    cfg = WORK / 'active.json'
    cfg.write_text(json.dumps(settings, ensure_ascii=False), encoding='utf8')
    subprocess.run([str(PY), '-u', '-m', 'src.cli', '--config', str(cfg), '--command', command, *args],
                   cwd=WORK, check=True)
def run_pipeline(config):
    launch(config, 'run')
    return read_json(Path(config['output_dir']) / 'reports/processing_report.json')

probe = WORK / 'probe'
launch(dict(config, output_dir=str(probe)), 'verify')
env = read_json(probe / 'reports/environment_report.json')
print(env['python'], env['device'], env['cuda'])
print(env['nvidia_smi'][:900])
print({k: v for k,v in env['packages'].items() if k.lower().startswith(('paddle','numpy','pydantic','opencv'))})
""")
md("""
## 5 · Google Drive
**Required each session. No edits.** Approve the Drive request and check the printed workspace. For export-only stop after this cell and run `launch(config, 'export')` separately. The normal run refreshes a source mirror. Keep edits outside that mirror. Input discovery only examines direct children and never changes an input. The first nonempty supported folder wins.
""")
code("""
if COLAB:
    from google.colab import drive
    drive.mount('/content/drive', force_remount=False)
ROOT = Path(config['output_dir'])
OUT = ROOT / 'outputs'
if COLAB and not ROOT.resolve().is_relative_to(Path('/content/drive').resolve()):
    print("Warning: results outside mounted Drive can be lost on disconnection.")
print('Workspace', ROOT)
""")
md("""
## 6 · Process the selected scans and create the delivery
**Required for a normal run or resume. No edits.** Expect file counts, page progress, validation results and exact paths. This step runs the full selection once, saves checkpoints, generates JSONL and optionally creates `DATA_ENGINEERING_HANDOVER.zip`. Wait for the summary before sharing. A sample run replaces current exports with that subset. After interruption rerun 2–6. No extra export step is needed.
""")
code("""
if ROOT.exists() and any(ROOT.iterdir()) and not (ROOT/'config/run.json').is_file():
    raise ValueError('Choose an empty output folder or a previous pipeline workspace.')
result = run_pipeline(config)
print('Processing report', result)
for name in sources:
    dest = ROOT / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(WORK / name, dest)
print('Structured data', OUT/'extracted_pages.jsonl')
""")
md("""
## 7 · Optional inventory and galleries

**No edits.** Run after 6 for image checks and to initialize the following galleries. After restart rerun 2–7 for a fresh review. The inventory shows filenames, hashes, dimensions and quality hints. Damaged files retain page records. Only a uniform neutral white raster bypasses inference. The inventory reads all selected files again without model inference.
""")
code("""
from PIL import Image, ImageDraw
if 'display' not in globals():
    from IPython.display import display
def gallery(items, width=340, columns=3):
    if not config['visualize']: return
    items = [(str(k), Path(p)) for k,p in items if Path(p).is_file()]
    if not items: return
    cols = min(len(items),columns)
    rows = (len(items)+cols-1)//cols
    height = int(width*1.42)+32
    canvas = Image.new('RGB',(cols*width,rows*height),'#f3f1ec')
    pen = ImageDraw.Draw(canvas)
    for j,(label,path) in enumerate(items):
        x,y = j%cols*width,j//cols*height
        pen.text((x+7,y+5),label[:46],fill='#182c36',font_size=14)
        try:
            with Image.open(path) as im:
                im.thumbnail((width-8,height-32))
                canvas.paste(im.convert('RGB'),(x+(width-im.width)//2,y+25))
        except OSError as e: print(path,e)
    display(canvas)
launch(config, 'inspect')
inventory = read_json(ROOT / 'reports/inventory.json')
limit = config['visual_limit']
for row in inventory[:limit]: print(row)
gallery([(r['filename'],r['path']) for r in inventory[:limit] if 'error' not in r],440,2)
first = inventory[0]['page_id']
""")
md("""
## 8 · Preprocessing
**Optional. No edits.** Run after section 7 in this session. The deskew estimator requires several agreeing horizontal segments distributed over the page. Expanded white borders preserve the corners. Check the alternatives for lost engraving detail and amplified watermarks. The supplied comparison includes diagnostic thresholds even when OCR does not use them.
""")
code("""
for r in inventory[:limit]:
    gallery([(n, ROOT / 'cache' / (r['page_id']+'_compare_'+n+'.png'))
             for n in ['rgb','gray','normalized','denoised','clahe','otsu','adaptive']],300,4)
""")
md("""
## 9 · First-page layout
**Optional. No edits.** After restart run through the preceding galleries first. Read the first saved checkpoint and compare layout overlays. To debug any stage separately call `debug('refinement')` or `debug('figures', 'scan_012.jpg')` with a filename inside the selected set. This runs its prerequisites and writes a preview, leaving the final JSONL untouched. Available names are analysis, layout, ocr, figures, refinement, kraken, critical, blocks, tables, structure, symbols, relationships, vlm and visualizations.

Compare the official rendering and our overlay. Label IDs come from the loaded predictor. Blank confidence means unavailable. Overlaps are reported before refinement. The raw result remains in `outputs/layout`.
""")
code("""
def debug(stage, filename=None):
    row = next(x for x in inventory if x['filename']==filename) if filename else inventory[0]
    launch(config, 'debug', '--filename', row['filename'], '--stage', stage, '--force')
    return read_json(ROOT / 'cache' / (row['page_id']+'_preview.json'))
def diagnose(page_id):
    launch(config,'diagnose','--page-id',page_id)
def overlays(page, names):
    gallery([(n,OUT/'visualizations'/(page['page_id']+'_'+n+'.png')) for n in names],450,2)
def checkpoint(page_id):
    return read_json(ROOT / 'checkpoints' / (page_id+'.json'))
page = checkpoint(first)
print(page['models'])
print('Overlaps',page['metadata'].get('overlaps',[])[:12])
print(page['layout'][:5])
gallery([('Official',OUT/'layout'/(first+'_layout.png')),
         ('Native boxes',OUT/'visualizations'/(first+'_layout.png'))],460,2)
""")
md("""
## 10 · OCR and reading order
**Optional. No edits.** After restart run through the preceding galleries first. Inspect the page boundary and excluded OCR before reading the ordered blocks. Each accepted or excluded line points to raw variants by evidence ID. The critical stage checks suspect measurements and spacing before constructing blocks. Compare accepted text with original readings and regional evidence in `metadata.critical_fields`. Normalized text includes Unicode normalization and candidate long-s readings supported by OCR alternatives. Check normalization notes against the image.
""")
code("""
print(page['metadata'].get('variants'))
print(page['metadata'].get('order_method'))
for b in page['text_blocks'][:12]: print(b['order'], b['type'], (b['text'] or '')[:115])
print(page['target_page'],page['quality'].get('excluded'))
overlays(page,['target','raw_ocr','ocr','suppressed','blocks','order'])
""")
md("""
## 11 · Tables and catalog entries
**Optional. No edits.** After restart run through the preceding galleries first. Ruled regions and aligned columns use spatial cells and optional SLANet_plus structure. A separate catalog parser joins wrapped descriptions to prices. Review digit strings against the image. Empty cell content stays null.
""")
code("""
def show_tables(page):
    for t in page['tables'][:4]:
        print(t['id'], t['method'], t['bbox'])
        for cell in t['cells'][:24]: print(cell['row'],cell['column'],cell['rowspan'],cell['colspan'],cell['text'])
    for e in page['catalog_entries'][:12]:
        print(e['item_number'], e['product_name'],e['price_text'],e['currency'],e['currency_source'],e['figure_reference'])
        for m in e['measurements']:
            print('   ', m['line_id'], m['text'], m['value'], m['unit'], m['alternatives'], 'review', m['review'])
    for t in page['price_lists']: print(t['columns'],t['entry_ids'])
    overlays(page,['catalog'])
    gallery([(t['id'],OUT/'tables'/(page['page_id']+'_'+t['id']+'.png')) for t in page['tables'][:4]])
show_tables(page)
""")
md("""
## 12 · Illustrations
**Optional. No edits.** After restart run through the preceding galleries first. Connected ink groups and layout proposals are checked against OCR evidence. Figure IDs stay with their original crops. Check each derived description against its linked catalog entry. Unresolved figures are flagged for future review.
""")
code("""
def show_figures(page):
    overlays(page,['figures'])
    gallery([(f['id']+'  ref '+str(f['reference']),ROOT/f['crop']) for f in page['figures'][:9]],280,3)
    for f in page['figures'][:9]: print(f['id'],f['reference'],f['description'],f['description_source'],f['description_entry'])
show_figures(page)
""")
md("""
## 13 · Scientific symbols
**Optional. No edits.** After restart run through the preceding galleries first. Only isolated OCR signs or conservative component candidates are proposed. Inspect each crop and word association. An unsupported transcription remains null. Inline and faint signs can be missed.
""")
code("""
def show_symbols(page):
    print('Symbol candidates',len(page['symbols']))
    gallery([(s['id']+' '+str(s['unicode'])+' '+str(s['word']),ROOT/s['crop']) for s in page['symbols'][:12]],165,4)
show_symbols(page)
""")
md("""
## 14 · Optional local workers
**Optional. No edits.** After restart run through the preceding galleries first. Kraken uses [CATMuS-Print Tiny](https://zenodo.org/records/10602357) on flagged lines and stores alternatives. Qwen runs only for selected crops, one at a time, in FP16 with a 10 GiB free-VRAM guard. Check the [Qwen Research License](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct/blob/main/LICENSE) before enabling it. The guard is a budget estimate. Insufficient memory and invalid responses are recorded for review. The VLM never overwrites printed text. Enable either worker in section 2 and rerun from there.
""")
code("""
print({k:page['metadata'].get('stages',{}).get(k) for k in ['kraken','vlm']})
print('Generated suggestions', page['generated'][:3])
print('Kraken alternatives', [a for l in page['lines'] for a in l['alternatives'] if 'CATMuS' in a['source']][:4])
""")
md("""
## 15 · Relationships
**Optional. No edits.** After restart run through the preceding galleries first. Each candidate points to evidence on the same page. Verify repeated numbers, suffixes and spatial proximity before accepting a match.
""")
code("""
for link in page['relationships'][:18]: print(link)
print('Refinement',page['metadata'].get('refined_regions',[])[:2])
""")
md("""
## 16 · JSON validation
**Optional. No edits.** After restart run through the preceding galleries first. The worker applies Pydantic validation to every stage and final record. Boxes are half-open [left, top, right, bottom] in stored original pixels. Top left is the origin. All raw model coordinates remain in their native files. The schema is persisted to config/page.schema.json.
""")
code("""
schema = read_json(ROOT/'config/page.schema.json')
print('Page fields',list(schema['properties']))
print('Quality', page['quality'])
print('Warnings',page['warnings'][:10], 'Errors',page['errors'])
""")
md("""
## 17 · Single-page test
**Optional. No edits.** After restart run through the preceding galleries first. Inspect the first checkpoint before scaling. Use `diagnose(first)` for stage tracebacks. Status complete means processing finished. Manual verification is separate.
""")
code("""
def summary(p):
    print(p['filename'],p['status'],round(p['seconds'],2),'s',
          {k:len(p[k]) for k in ('lines','text_blocks','tables','catalog_entries','figures','symbols')})
    if p['errors']: print(p['errors'])
summary(page)
for k,v in page['metadata'].get('stages',{}).items(): print(k,v['status'],round(v.get('seconds',0),2))
overlays(page,['review'])
""")
md("""
## 18 · More pages
**Optional. No edits.** After restart run through the preceding galleries first. Inspect additional selected pages up to `visual_limit`. Expect summaries and any available overlays or crops.
""")
code("""
for r in inventory[1:limit]:
    p = checkpoint(r['page_id'])
    summary(p)
    overlays(p,['layout','target','raw_ocr','ocr','suppressed','blocks','order','review'])
    show_tables(p)
    show_figures(p)
    show_symbols(p)
""")
md("""
## 19 · Ten-page evaluation
**Optional. No cell edits.** Rerun after annotation changes with sections 2–5 loaded. Full mode proposes up to ten distinct pages covering different content and difficulty. Review coverage of both books and replace candidates if necessary. Development hashes are excluded. Copy `evaluation/ground_truth_template.jsonl` to `evaluation/ground_truth.jsonl`, annotate independently and mark reviewed records true. Rerun this section. A null field is unscored and an empty list means verified absence. Check the printed evaluation status. Manual scores require independent annotations.

Scores from prediction models are never used as accuracy figures. The report separates automated processing checks and ground-truth comparisons.
""")
code("""
launch(config,'evaluate')
print(json.dumps(read_json(ROOT/'evaluation/evaluation_report.json'),indent=2)[:4000])
""")
md("""
## 20 · Final exports and reports
**Optional. No edits.** Recheck the current selection after sections 2–6. Expect records validated and file sizes. After a restart load 2–5 with the same selection first. Start with `outputs/extraction_summary.json` and `outputs/DATA_DICTIONARY.md`. All handover image paths resolve from `outputs/`. To rebuild only these views from the saved pages, use `launch(config, 'export')` after setup and Drive mounting. This leaves training and approvals untouched.

Review `outputs/review_queue/index.jsonl`. After verifying every target field against a scan, enter its page ID and target hash in `config/approved.json` as a JSON object mapping IDs to hashes. Rerun the batch to rebuild the trusted file. Never approve an unresolved target. See `reports/excluded.jsonl` for exclusion reasons. No training runs here.
""")
code("""
launch(config,'validate')
print(read_json(OUT/'extraction_summary.json'))
for f in [OUT/'pages.jsonl', OUT/'extracted_pages.jsonl', OUT/'review_required.jsonl',
          OUT/'extracted_page.schema.json', OUT/'DATA_DICTIONARY.md',
          OUT/'finetuning.jsonl',ROOT/'reports/NOTES.md',
          ROOT/'reports/model_benchmark.json', ROOT/'evaluation/evaluation_report.json']:
    print(f, f.stat().st_size,'bytes')
print(read_json(ROOT/'reports/processing_report.json'))
print((ROOT/'reports/development_report.md').read_text(encoding='utf8')[:1600])
""")

nb.validate(book)
nb.write(book, ROOT / "Historical_Document_AI_Colab.ipynb")
print(len(book.cells), "cells", len(payload), "source bytes")
