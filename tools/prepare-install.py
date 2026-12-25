# SPDX-License-Identifier: GPL-3.0-or-later
"""Rebuild the local skill branch from committed, reviewed files on main. Never pushes."""
from subprocess import check_output
from pathlib import Path
import os

os.chdir(Path(__file__).resolve().parents[1])
def git(*args, data=None):
    return check_output(['git', *args], input=data, text=True).strip()

files = ['SKILL.md','references/workflow.md','references/sourcing.md',
         'scripts/catalog.py','scripts/sample.py','agents/openai.yaml','assets/brief.md','examples/dining.json',
         'references/blender.md','references/design.md','references/survey.md','references/tools.md',
         'scripts/kit.py','scripts/layout.py','scripts/plan_svg.py','scripts/studio.py']
names = git('ls-tree','--name-only','main').splitlines()
files += [name for name in names if name in ('LICENSE','LICENSE.md','LICENSE.txt','NOTICE')]
def tree(paths, prefix=""):
    entries=[]
    for name in sorted(set(p.split('/')[0] for p in paths)):
        children=[p.split('/',1)[1] for p in paths if p.startswith(name+'/')]
        if children:
            entries.append(f'040000 tree {tree(children, prefix+name+chr(47))}\t{name}')
        else:
            path=prefix+name
            entries.append(f"100644 blob {git('rev-parse','main:'+path)}\t{name}")
    return git('mktree',data='\n'.join(entries)+'\n')
root=git('mktree',data=f'040000 tree {tree(files)}\tblender-interior-design\n')
ref='refs/heads/skill'
old=git('for-each-ref','--format=%(objectname)',ref)
if old and git('rev-parse',old+'^{tree}')==root:
    print('Already current')
else:
    if 'branch '+ref in git('worktree','list','--porcelain').splitlines():
        raise SystemExit('Switch away from the skill branch first')
    parent=['-p',old] if old else []
    commit=git('commit-tree',root,*parent,'-m','Package the standalone skill')
    git('update-ref',ref,commit,old or '0'*len(commit))
    print(commit)
