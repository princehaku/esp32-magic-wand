from pathlib import Path
import zipfile,json,hashlib
ROOT=Path(__file__).resolve().parent
excluded={'datasheets','previews','__pycache__'}
files=[p for p in sorted(ROOT.rglob('*')) if p.is_file() and not excluded.intersection(p.relative_to(ROOT).parts) and p.suffix not in ['.zip','.kicad_prl'] and p.name not in ['overview.pdf','.DS_Store','bundle_info.json']]
archive=ROOT/'wand_revA_circuit_draft.zip'
manifest=[{'file':str(p.relative_to(ROOT)),'size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p in files:z.write(p,'wand_revA/'+str(p.relative_to(ROOT)))
 z.writestr('wand_revA/BUNDLE_MANIFEST.json',json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert len(z.infolist())==len(manifest)+1
 for item in manifest:
  assert hashlib.sha256(z.read('wand_revA/'+item['file'])).hexdigest()==item['sha256']
info={'archive':str(archive),'entries_verified':len(manifest)+1,'bytes':archive.stat().st_size,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest()}
(ROOT/'bundle_info.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(info,ensure_ascii=False,indent=2))
