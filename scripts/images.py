#!/usr/bin/env python3
"""Cache pinned official image. Never accept an unverified partial download."""
import argparse
import fcntl
import gzip
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
DEFAULT_MODEL = 'pi3'


def model_configs(root):
 models = json.loads((root/'config/pi-images.json').read_text())
 models[DEFAULT_MODEL] = json.loads((root/'config/images.json').read_text())
 return models


def image_config(model, root):
 config = model_configs(root)[model]
 if model == DEFAULT_MODEL:
  return config
 arch, version = config['architecture'], config['version']
 url = f'https://mirrors.o2switch.fr/batocera/{arch}/stable/{version}/batocera-{arch}-{version}-{config["date"]}.img.gz'
 return dict(config, url=url, checksum_url=url+'.md5')

def verify(path,expected):
 h=hashlib.md5()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(4*1024*1024),b''):h.update(block)
 if h.hexdigest()!=expected:raise ValueError(f'MD5 incorreto: {path}; não será utilizado.')
 # Verify gzip CRC without retaining a second multi-GB file.
 with gzip.open(path,'rb') as f:
  while f.read(4*1024*1024):pass
 return h.hexdigest()
def download(config, path, verify_only):
 checksum=path.with_suffix(path.suffix+'.md5')
 url=config['url']
 if not verify_only and not (path.exists() and checksum.exists()):
  subprocess.run(['curl','-fL','--retry','3','--connect-timeout','20','--max-time','120','-o',str(checksum)+'.part',config['checksum_url']],check=True)
  Path(str(checksum)+'.part').replace(checksum)
 text=checksum.read_text();match=re.search(r'\b[0-9a-fA-F]{32}\b',text)
 if not match:raise ValueError('Checksum oficial indisponível ou inválido')
 if not path.exists():
  partial=Path(str(path)+'.part')
  if verify_only:raise ValueError('Imagem ainda não descarregada')
  complete=False
  if partial.exists():
   h=hashlib.md5()
   with partial.open('rb') as f:
    for block in iter(lambda:f.read(4*1024*1024),b''):h.update(block)
   complete=h.hexdigest()==match[0].lower()
  if not complete:
   subprocess.run(['curl','-fL','--retry','3','--connect-timeout','20','--speed-time','120','--speed-limit','1024','-C','-','-o',str(partial),url],check=True)
  try:verify(partial,match[0].lower())
  except (ValueError, EOFError, gzip.BadGzipFile):
   partial.unlink()
   raise
  partial.replace(path)
 else:verify(path,match[0].lower())
 print('Imagem verificada (MD5 oficial + CRC gzip):',path)
 return match[0].lower()


def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--dry-run', action='store_true')
 parser.add_argument('--verify-only', action='store_true')
 parser.add_argument('--model', choices=sorted(model_configs(ROOT)), default=DEFAULT_MODEL)
 args=parser.parse_args()
 config=image_config(args.model, ROOT)
 path=ROOT/'cache/images'/config['url'].rsplit('/',1)[1]
 if args.dry_run:
  print('Imagem oficial:',config['url'],'\nDestino:',path,'\nChecksum:',config['checksum_url'])
  return
 path.parent.mkdir(parents=True, exist_ok=True)
 with path.with_suffix('.lock').open('a') as lock:
  fcntl.flock(lock, fcntl.LOCK_EX)
  checksum=download(config, path, args.verify_only)
  report=path.parent/('verified.json' if args.model==DEFAULT_MODEL else f'{args.model}-verified.json')
  report.write_text(json.dumps(dict(file=path.name,md5=checksum,source=config['url']),indent=2))

if __name__=='__main__':
 try:main()
 except (ValueError,EOFError,OSError,subprocess.CalledProcessError) as e:sys.exit(str(e))
