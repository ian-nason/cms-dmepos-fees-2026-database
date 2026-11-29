"""Retain official fee archives; ingest complete recognized CSV products without format duplicates."""
from pathlib import Path
import json,requests,hashlib,zipfile,csv,io,re,shutil,datetime
import duckdb
from build import q,sha,dump,RESERVE
ROOT=Path(__file__).resolve().parent;root=ROOT/'fees2026';root.mkdir(exist_ok=True);archives=root/'archives';archives.mkdir(exist_ok=True)
inventory=json.loads(((ROOT/'cms-all-fee-links.json' if (ROOT/'cms-all-fee-links.json').exists() else ROOT.parent/'cms-registry/evidence/2026-11-29/cms-all-fee-links.json')).read_text())
c=duckdb.connect(str(root/'fees.duckdb'),config={'threads':'1','memory_limit':'256MiB','max_temp_directory_size':'256MiB','temp_directory':str(root/'spill')})
c.execute('create table if not exists _metadata(table_name varchar primary key,row_count bigint,description varchar,source_url varchar,built_at timestamp)')
c.execute('create table if not exists _columns(table_name varchar,column_name varchar,data_type varchar,description varchar)')
c.execute('create table if not exists _source_rows(archive varchar,member varchar,source_row integer,classification varchar,cells_json varchar)')
seen=set();results=[]
for edition in [e for e in inventory if e['title'].startswith('DME26-')]:
 for dl in edition['downloads']:
  url=dl['url']
  if url in seen:continue
  seen.add(url);tag=hashlib.sha256(url.encode()).hexdigest()[:12];cached=ROOT/'fees/archives'/(tag+'.zip');p=cached if cached.exists() else archives/(tag+'.zip');receipt=archives/(tag+'.json')
  if receipt.exists():results.append(json.loads(receipt.read_text()));continue
  record=dict(edition=edition['title'],landing_page=edition['url'],url=url,tables=[],excluded_members=[],status='pending',free_before=shutil.disk_usage(root).free)
  try:
   assert shutil.disk_usage(root).free>RESERVE+256*1024**2
   if not p.exists():
    with requests.get(url,stream=True,timeout=(20,90)) as r:
     r.raise_for_status()
     with p.open('xb') as out:
      n=0
      for b in r.iter_content(1048576):
       n+=len(b);assert n<64*1024**2,'Archive exceeds bounded single-edition allowance';assert shutil.disk_usage(root).free>RESERVE+len(b);out.write(b)
   record.update(archive_bytes=p.stat().st_size,sha256=sha(p),retrieved_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
   with zipfile.ZipFile(p) as z:
    assert z.testzip() is None;members=z.namelist();csvmembers=[n for n in members if n.lower().endswith('.csv') and '__MACOSX' not in n]
    for n in members:
     if n not in csvmembers:record['excluded_members'].append(dict(name=n,reason='Alternative format or document; retained in original archive. CSV preferred where present; no distinct-table claim for unparsed formats.'))
    for index,n in enumerate(csvmembers):
     b=z.read(n)
     try:s=b.decode('utf-8-sig');encoding='utf-8-sig'
     except UnicodeDecodeError:s=b.decode('cp1252');encoding='cp1252'
     rows=list(csv.reader(io.StringIO(s,newline='')));header_i=next((i for i,r in enumerate(rows) if r and (r[0].strip().upper()=='HCPCS' or (r[0].strip().upper() in ('STATE','CBA STATE') and any('ZIP' in k.upper() for k in r)))),None)
     if header_i is None:record['excluded_members'].append(dict(name=n,reason='No recognized HCPCS/ZIP header; retained for explicit parser review'));continue
     header=rows[header_i];cols=[]
     for j,k in enumerate(header):
      name=k.strip() or 'blank_column_'+str(j+1)
      if name.lower() in [x.lower() for x in cols]:name+='__'+str(j+1)
      cols.append(name)
     data=[];audit=[];isfee=header[0].strip().upper()=='HCPCS'
     for i,r in enumerate(rows):
      isdata=i>header_i and bool(r) and bool(re.fullmatch(r'[A-Z][0-9]{4}|[0-9]{5}',r[0].strip()) if isfee else re.fullmatch('[A-Z]{2}',r[0].strip()))
      kind='data' if isdata else 'header' if i==header_i else 'blank' if not any(v.strip() for v in r) else 'preamble_or_note'
      audit.append((tag,n,i+1,kind,json.dumps(r,ensure_ascii=False)))
      if isdata:
       assert len(r)<=len(cols) or not any(r[len(cols):]),(n,i,'unexpected populated excess columns')
       data.append(tuple((r+['']*len(cols))[:len(cols)]+[edition['title'],n,str(i+1)]))
     assert data,(n,'empty product')
     table='fees_'+re.sub('[^a-z0-9]+','_',edition['title'].lower()).strip('_')+'_'+tag+'_'+str(index+1)
     c.execute('begin')
     try:
      c.execute('create table '+q(table)+' ('+','.join(q(k)+' varchar' for k in cols+['source_edition','source_member','source_row'])+')')
      c.execute('insert into '+q(table)+' select '+','.join('r['+str(i+1)+']' for i in range(len(data[0])))+' from unnest(?::varchar[][]) t(r)',[data]);c.execute('insert into _source_rows select r[1],r[2],r[3]::integer,r[4],r[5] from unnest(?::varchar[][]) t(r)',[[[str(y) for y in x] for x in audit]])
      assert c.execute('select * from '+q(table)+' order by rowid').fetchall()==data
      restored=c.execute('select cells_json from _source_rows where archive=? and member=? order by source_row',[tag,n]).fetchall();assert [json.loads(x[0]) for x in restored]==rows
      c.execute('insert into _metadata values(?,?,?,?,current_timestamp)',[table,len(data),edition['title']+' / '+n,url]);c.executemany('insert into _columns values(?,?,?,?)',[(table,k,'VARCHAR','Original CMS column: '+orig) for k,orig in zip(cols,header)])
      c.execute('commit');c.execute('checkpoint')
     except Exception:c.execute('rollback');raise
     record['tables'].append(dict(table=table,member=n,encoding=encoding,rows=len(data),source_rows=len(rows),header_row=header_i+1,original_header=header,columns=cols,member_sha256=hashlib.sha256(b).hexdigest(),all_source_rows_preserved=True,all_cells_equal=True))
    record['status']='recognized_csv_products_validated' if record['tables'] else 'archive_retained_needs_legacy_format_parser'
  except Exception as e:record['status']='blocked';record['error']=str(e)
  record['free_after']=shutil.disk_usage(root).free;dump(receipt,record);results.append(record);print(record['edition'],record['status'],len(record['tables']),flush=True)
c.close();dump(root/'INVENTORY_CHECKPOINT.json',dict(status='CSV products validated individually; coherent edition selection, semantics, R/Python and publication pending',archives=results,database_sha256=sha(root/'fees.duckdb')))
