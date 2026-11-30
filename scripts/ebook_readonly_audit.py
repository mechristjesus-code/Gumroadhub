#!/usr/bin/env python3
"""Read-only ebook inventory audit. Hashes file bytes; never writes to source files."""
import argparse, hashlib, json, os, stat
from pathlib import Path
from datetime import datetime, timezone

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('library',type=Path,help='Existing ebook library directory')
    ap.add_argument('--output',type=Path,help='New manifest path; refuses to overwrite')
    ap.add_argument('--max-mb',type=int,default=2048)
    args=ap.parse_args()
    root=args.library.expanduser().resolve(strict=True)
    if not root.is_dir(): ap.error('library must be a directory')
    records=[]
    for base,dirs,files in os.walk(root,followlinks=False):
        dirs[:]=sorted(d for d in dirs if not (Path(base)/d).is_symlink())
        for name in sorted(files):
            p=Path(base)/name
            try:
                st=p.lstat()
                if not stat.S_ISREG(st.st_mode): continue
                rel=str(p.relative_to(root))
                rec={'path':rel,'name':name,'extension':p.suffix.lower(),'size_bytes':st.st_size,'modified_utc':datetime.fromtimestamp(st.st_mtime,timezone.utc).isoformat()}
                if st.st_size>args.max_mb*1024*1024: rec['audit_status']='SKIPPED_SIZE_LIMIT'
                else: rec['sha256']=digest(p);rec['audit_status']='HASHED_READ_ONLY'
                records.append(rec)
            except (OSError,PermissionError) as exc: records.append({'path':str(p.relative_to(root)),'audit_status':'ERROR','error':str(exc)})
    manifest={'schema':1,'created_utc':datetime.now(timezone.utc).isoformat(),'library_root':str(root),'mode':'READ_ONLY_METADATA_AND_SHA256','originals_modified':False,'files':records}
    payload=json.dumps(manifest,indent=2)+'\n'
    if args.output:
        out=args.output.expanduser()
        if out.exists(): ap.error('output exists; refusing to overwrite')
        out.parent.mkdir(parents=True,exist_ok=True)
        with out.open('x',encoding='utf-8') as f:f.write(payload)
        print('Manifest:',out)
    else: print(payload,end='')
    print('Files audited:',len(records))
if __name__=='__main__': main()
