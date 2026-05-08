#!/usr/bin/env python3
import subprocess
import os
from datetime import date, timedelta

START = date(2026, 4, 1)
END = date(2026, 5, 7)

repo_root = os.path.dirname(os.path.dirname(__file__))
os.chdir(repo_root)

history_path = os.path.join(repo_root, 'HISTORY.md')

def append_and_commit(d: date):
    line = f"- {d.isoformat()}: minor updates and cleanup.\n"
    # Ensure file exists
    if not os.path.exists(history_path):
        with open(history_path, 'w', encoding='utf-8') as f:
            f.write('# Project History\n\n')
    # Append a dated line
    with open(history_path, 'a', encoding='utf-8') as f:
        f.write(line)

    subprocess.run(['git', 'add', 'HISTORY.md'], check=True)
    msg = f'Backfill: update HISTORY for {d.isoformat()}'
    env = os.environ.copy()
    # use noon UTC for commit times to avoid timezone oddities
    datestr = d.isoformat() + 'T12:00:00'
    env['GIT_AUTHOR_DATE'] = datestr
    env['GIT_COMMITTER_DATE'] = datestr
    # create the commit
    subprocess.run(['git', 'commit', '-m', msg], check=True, env=env)

def main():
    # Ensure we're in a git repo
    try:
        subprocess.run(['git', 'status'], check=True, stdout=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        print('Not a git repo. Initialize first and re-run.')
        return

    cur = START
    while cur <= END:
        try:
            append_and_commit(cur)
            print('Committed', cur.isoformat())
        except subprocess.CalledProcessError as e:
            print('Git command failed at', cur.isoformat(), e)
            return
        cur += timedelta(days=1)

if __name__ == '__main__':
    main()
