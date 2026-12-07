"""Capture actual installed distribution licenses, not guessed transitive notices."""
import hashlib
from importlib.metadata import distributions
import json
from pathlib import Path
import sys
rows=[]
for d in sorted(distributions(),key=lambda d:d.metadata["Name"].lower()):
    license_files={}
    for f in d.files or []:
        if "license" in str(f).lower() or "copying" in str(f).lower() or "notice" in str(f).lower():
            p=d.locate_file(f)
            if p.is_file():
                license_files[str(f)]=hashlib.sha256(p.read_bytes()).hexdigest()
    rows.append({"name":d.metadata["Name"],"version":d.version,
                 "license_expression":d.metadata.get("License-Expression"),
                 "license":d.metadata.get("License"),
                 "classifiers":[c for c in d.metadata.get_all("Classifier",[]) if c.startswith("License ::")],
                 "license_file_sha256":license_files})
Path(sys.argv[1]).write_text(json.dumps(rows,indent=2)+"\n",encoding="utf-8")
