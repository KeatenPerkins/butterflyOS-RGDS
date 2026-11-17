#!/usr/bin/env python3
"""Summarize a completed benchmark directory without treating battery estimates as measured power."""
import csv,json,statistics,sys
from pathlib import Path
p=Path(sys.argv[1]); rows=list(csv.DictReader((p/'system.csv').open())); meta=json.loads((p/'metadata.json').read_text())
if not rows:raise SystemExit('No samples')
complete=json.loads((p/'complete.json').read_text()) if (p/'complete.json').exists() else {'complete':False}
print('# '+meta['label']+'\n')
print('Notes: '+meta['notes']+'\n')
print('Completed: %s; %d samples; %.1f seconds.\n'%(complete['complete'],len(rows),float(rows[-1]['elapsed_seconds'])))
print('| Metric | Average | Minimum | Maximum |\n|---|---:|---:|---:|')
metrics=[('cpu_busy_percent','Total CPU busy (%)',1),('mem_available_kib','Available RAM (MiB)',1/1024),('logger_sample_ms','Sampling elapsed time (ms)',1)]
for key in rows[0]:
 if key.startswith('thermal_'):metrics.append((key,key.replace('thermal_','').replace('_millidegrees_c','')+' (°C)',.001))
 elif key.startswith('cpu_') and key.endswith('_scaling_cur_freq'):metrics.append((key,key+' (MHz)',.001))
 elif key.startswith('devfreq_') and key.endswith('_cur_freq'):metrics.append((key,key+' (MHz)',.000001))
for key,label,scale in metrics:
 values=[]
 for row in rows[1:]:
  try:values.append(float(row[key])*scale)
  except (ValueError,KeyError):pass
 if values:print('| %s | %.2f | %.2f | %.2f |'%(label,statistics.mean(values),min(values),max(values)))
print('\nBattery fields are uncalibrated driver estimates; no power/runtime conclusion is inferred. FPS and audio quality require separate observations.')
print('\n| Battery attribute | First raw value | Last raw value |\n|---|---|---|')
for key in rows[0]:
 if key.startswith('power_') and any(x in key for x in ('capacity','status','current_now','voltage_now','online')):print('| %s | %s | %s |'%(key,rows[0][key],rows[-1][key]))
