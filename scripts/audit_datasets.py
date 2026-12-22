#!/usr/bin/env python3
"""Inventory local source tables independently; README files are metadata, never tables."""
import argparse,csv,hashlib
from pathlib import Path
import pandas as pd
DOC_NAMES={'readme','readme.md','readme.csv','codebook','notes'}
def read_tables(p):
 s=p.suffix.lower()
 if p.stem.lower() in DOC_NAMES or p.name.lower() in DOC_NAMES:
  return []
 if s=='.csv':
  # Sniff each CSV independently; Red Kite source tables and README use semicolons.
  sample=p.read_text(encoding='utf-8-sig', errors='strict')[:8192]
  sep=';' if sample.splitlines() and sample.splitlines()[0].count(';') > sample.splitlines()[0].count(',') else ','
  d=pd.read_csv(p, sep=sep, encoding='utf-8-sig')
  if d.shape[1] == 1 and any(ch in sample.splitlines()[0] for ch in ';,\t'):
   raise ValueError(f'suspicious one-column parse despite delimiter in header; detected separator={sep!r}')
  return [(f'csv sep={sep!r}',d)]
 if s in ('.xlsx','.xls'):
  x=pd.ExcelFile(p)
  return [(sh,pd.read_excel(p,sheet_name=sh)) for sh in x.sheet_names]
 if s=='.parquet': return [('parquet',pd.read_parquet(p))]
 return []
def main():
 a=argparse.ArgumentParser();a.add_argument('--raw-dir',default='data/raw');a.add_argument('--output',default='reports/schema_inventory.csv');a.add_argument('--errors',default='reports/audit_errors.txt');args=a.parse_args()
 fields=['dataset','source_file','sheet_table','row_count','column_count','field','dtype','nonmissing_count','missing_count','missing_percent','unit_meaning','evidence_status']
 errors=[]; out=Path(args.output);out.parent.mkdir(parents=True,exist_ok=True)
 with out.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
  for p in sorted(Path(args.raw_dir).rglob('*')):
   if not p.is_file() or p.name=='.DS_Store' or p.suffix.lower() not in {'.csv','.xlsx','.xls','.parquet'} or p.stem.lower() in DOC_NAMES: continue
   try:
    for sheet,df in read_tables(p):
     for c in df.columns:
      m=int(df[c].isna().sum()); n=len(df)
      w.writerow(dict(dataset=p.parent.name,source_file=str(p),sheet_table=sheet,row_count=n,column_count=len(df.columns),field=str(c),dtype=str(df[c].dtype),nonmissing_count=n-m,missing_count=m,missing_percent=round(m*100/n,3) if n else '',unit_meaning='',evidence_status='FILE-VERIFIED; semantics require documentation'))
   except Exception as e: errors.append(f'{p}: {type(e).__name__}: {e}')
 Path(args.errors).write_text('\n'.join(errors)+('\n' if errors else 'No unreadable tabular files.\n'))
 print(f'Inventory: {out}; errors: {args.errors}; unreadable files: {len(errors)}')
if __name__=='__main__': main()
