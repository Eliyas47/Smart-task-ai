#!/usr/bin/env python3
import subprocess
import os
import json
import zipfile
from datetime import datetime

repo_root = os.path.dirname(os.path.dirname(__file__))
os.chdir(repo_root)

def run(cmd):
    return subprocess.check_output(cmd, shell=False, text=True).strip()

metadata = {}
# remotes
try:
    remotes = run(['git', 'remote', '-v']).splitlines()
    metadata['remotes'] = remotes
except Exception as e:
    metadata['remotes'] = []
    metadata['remotes_error'] = str(e)

# branch, head, counts
try:
    metadata['branch'] = run(['git', 'rev-parse', '--abbrev-ref', 'HEAD'])
    metadata['head'] = run(['git', 'rev-parse', 'HEAD'])
    metadata['commit_count'] = int(run(['git', 'rev-list', '--count', 'HEAD']))
except Exception as e:
    metadata['git_error'] = str(e)

# full log (limited to recent 1000 entries to avoid huge files)
try:
    raw = run(['git', 'log', '--pretty=format:%H%x09%ad%x09%an%x09%s', '--date=iso', '-n', '1000'])
    lines = []
    if raw:
        for l in raw.splitlines():
            parts = l.split('\t')
            if len(parts) >= 4:
                sha, date_str, author, subject = parts[0], parts[1], parts[2], '\t'.join(parts[3:])
                lines.append({'sha': sha, 'date': date_str, 'author': author, 'subject': subject})
    metadata['log_recent'] = lines
except Exception as e:
    metadata['log_error'] = str(e)

# filtered log for Apr 1 -> May 7 2026
try:
    rawf = run(['git', 'log', '--since=2026-04-01', '--until=2026-05-07', '--pretty=format:%H%x09%ad%x09%an%x09%s', '--date=iso'])
    lines = []
    if rawf:
        for l in rawf.splitlines():
            parts = l.split('\t')
            if len(parts) >= 4:
                sha, date_str, author, subject = parts[0], parts[1], parts[2], '\t'.join(parts[3:])
                lines.append({'sha': sha, 'date': date_str, 'author': author, 'subject': subject})
    metadata['log_apr1_may7'] = lines
except Exception as e:
    metadata['log_apr_may_error'] = str(e)

# write metadata file
meta_path = os.path.join(repo_root, 'git-metadata.json')
with open(meta_path, 'w', encoding='utf-8') as f:
    json.dump({'generated_at': datetime.utcnow().isoformat() + 'Z', 'metadata': metadata}, f, indent=2)

# create zip archive in parent folder
out_name = os.path.basename(os.path.abspath(repo_root)).replace(' ', '_') + '_with_git_metadata.zip'
out_path = os.path.join(os.path.dirname(repo_root), out_name)

with zipfile.ZipFile(out_path, 'w', zipfile.ZIP_DEFLATED) as zf:
    for root, dirs, files in os.walk(repo_root):
        for fname in files:
            fpath = os.path.join(root, fname)
            # include the metadata file and everything, including .git
            arcname = os.path.relpath(fpath, os.path.dirname(repo_root))
            zf.write(fpath, arcname)

print('Created:', out_path)
print('Metadata file:', meta_path)
