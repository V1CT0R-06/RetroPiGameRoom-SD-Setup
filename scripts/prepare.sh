#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
model=pi3
dry_run=false
while [[ "$#" -gt 0 ]]; do
 case "$1" in
  --dry-run) dry_run=true; shift ;;
  --model)
   [[ "$#" -ge 2 ]] || { echo 'Indica o modelo: pi1, pi2, pi3, pi4 ou pi5.'; exit 1; }
   model="$2"; shift 2 ;;
  -h|--help) echo 'Uso: ./prepare.sh [--model pi1|pi2|pi3|pi4|pi5] [--dry-run]'; exit 0 ;;
  *) echo "Opção desconhecida: $1"; exit 1 ;;
 esac
done
case "$model" in
 pi1|pi2|pi3|pi4|pi5) ;;
 *) echo 'Indica o modelo: pi1, pi2, pi3, pi4 ou pi5.'; exit 1 ;;
esac
echo "Sistema: $(uname -s) / $(uname -m)"
for name in python3 git curl; do command -v "$name" || { echo "Falta $name."; exit 1; }; done
python3 -c 'import sys; assert sys.version_info >= (3,10), "É necessário Python >=3.10"'
if "$dry_run"; then
 python3 scripts/images.py --model "$model" --dry-run
 python3 scripts/master.py --model "$model" --dry-run
 echo 'DRY RUN: sem instalação, download, formatação ou acesso a discos.'
 exit 0
fi
# Native filesystem tools manipulate image FILES. No VM or filesystem driver.
python3 - <<'PY'
import sys,subprocess,os
sys.path.insert(0,'scripts')
from master import tool
missing=[]
for package,names in [('e2fsprogs',['mke2fs','e2fsck','debugfs','resize2fs']),('mtools',['mcopy','mtype','mdir']),('sevenzip',['7z'])]:
 try:
  for name in names:tool(name)
 except ValueError:missing.append(package)
if missing:
 import shutil
 if not shutil.which('brew'):sys.exit('Falta Homebrew para instalar: '+', '.join(missing))
 env=dict(os.environ,HOMEBREW_NO_AUTO_UPDATE='1',HOMEBREW_NO_INSTALL_CLEANUP='1',HOMEBREW_NO_INSTALLED_DEPENDENTS_CHECK='1')
 subprocess.run(['brew','install',*missing],env=env,check=True)
PY
python3 scripts/images.py --model "$model"
python3 scripts/master.py --model "$model"
