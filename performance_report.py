"""Post-capture measurements. No model calls, no fabricated scores."""
import math, statistics, hashlib, io
from pathlib import Path

def number(x):
    return type(x) in (float,int) and math.isfinite(x) and x >= 0

def metrics(summary):
    t=summary['telemetry']; results=summary['results']
    # Only use complete observations; never substitute zero for missing telemetry.
    rates=[]; tokens=[]; rows=0
    for r in results:
        for u in r.get('usage',[]):
            rows+=1
            tm=u.get('timings') or {}; use=u.get('usage') or {}
            speed=tm.get('predicted_per_second'); count=use.get('completion_tokens')
            if number(speed) and speed>0: rates.append(speed)
            if type(count) is int and count>=0: tokens.append(count)
    energy=t.get('gpu_energy_wh') or {}; coverage=t.get('energy_coverage') or {}; peak=t.get('peak_vram_mib') or {}
    complete=(len(energy)==2 and set(energy)==set(coverage)==set(peak) and all(number(x) for x in energy.values()) and all(number(x) and x<=1 for x in coverage.values()))
    return {'measurement_s':t['work_s'] if number(t.get('work_s')) else None,
            'median_generation_tokens_s':statistics.median(rates) if rates else None,
            'generation_rate_observations':len(rates),'recorded_model_responses':rows,
            'completion_tokens_observed':sum(tokens) if tokens else None,'token_count_observations':len(tokens),
            'combined_gpu_energy_wh':sum(energy.values()) if complete else None,
            'minimum_gpu_energy_coverage':min(coverage.values()) if complete else None,
            'peak_vram_mib':peak,'gpu_energy_wh':energy,'energy_coverage':coverage,
            'scope':'supervised worker window; excludes host CPU energy and post-capture rendering; rate median of reported completion speeds, not end-to-end throughput'}

def render(path, summary, chart=None, hardware_override=None):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from PIL import Image
    m=metrics(summary)
    def display(v,fmt): return fmt(v) if v is not None else 'N/A'
    def duration(v):
        n=round(v);return f'{n//60}m {n%60:02d}s'
    vals=[('MEASUREMENT TIME',display(m['measurement_s'],duration)),('MEDIAN GENERATION',display(m['median_generation_tokens_s'],lambda x:f'{x:.2f} tok/s')),('TWO-GPU ENERGY',display(m['combined_gpu_energy_wh'],lambda x:f'{x:.2f} Wh')),('TELEMETRY COVERAGE',display(m['minimum_gpu_energy_coverage'],lambda x:f'{100*x:.2f}%'))]
    h=summary.get('hardware') or {}; gpu=h.get('gpu_inventory',[])
    hardware=hardware_override or (' | '.join([str(h.get('cpu','CPU not recorded')),f"WSL RAM {h['wsl_ram_kib']/1048576:.1f} GiB" if number(h.get('wsl_ram_kib')) else 'WSL RAM not recorded']+[f'{g[3].replace("NVIDIA GeForce ","")} ({g[4]} MiB)' for g in gpu]) if gpu else 'Hardware metadata not recorded in this export')
    chart_image=None
    if chart is not None:
        with Image.open(chart) as im:chart_image=im.convert('RGB')
    w=chart_image.width if chart_image else 1800
    with plt.rc_context({'text.usetex':False,'text.parse_math':False,'font.family':'DejaVu Sans'}):
        fig=plt.figure(figsize=(w/150,3.3),facecolor='black')
        try:
            fig.text(.055,.90,'AURORA / MEASURED RUNTIME',color='#8ab8e8',fontsize=12,weight='bold')
            fig.text(.055,.79,str(summary.get('model','Model'))+('  |  Coated-EN Model  |  Exploratory / unscored' if summary.get('condition')=='coated-en' else ('  |  Coated Model  |  Exploratory / unscored' if summary.get('condition')=='coated' else '  |  Bare Model  |  Exploratory / unscored')),color='#f3f5fa',fontsize=13,weight='bold')
            for i,(label,value) in enumerate(vals):
                x=.055+i*.232
                fig.text(x,.57,label,color='#a8b2c2',fontsize=9)
                fig.text(x,.40,value,color='#f3f5fa',fontsize=20,weight='bold')
            fig.text(.055,.25,hardware,color='#a8b2c2',fontsize=8.5)
            fig.text(.055,.15,f"Generation rate: median of {m['generation_rate_observations']} reported responses. Energy: integrated GPU samples only.",color='#a8b2c2',fontsize=9)
            fig.text(.055,.065,'Runtime measurements are real; any C7 score chart above is synthetic. No official capability scores.',color='#8ab8e8',fontsize=9)
            buf=io.BytesIO();fig.savefig(buf,format='png',dpi=150,facecolor='black');buf.seek(0)
            with Image.open(buf) as im:panel=im.convert('RGB')
        finally:plt.close(fig)
    if chart_image:
        combined=Image.new('RGB',(w,chart_image.height+panel.height),'black');combined.paste(chart_image,(0,0));combined.paste(panel,(0,chart_image.height))
    else:combined=panel
    with Path(path).open('xb') as f:combined.save(f,format='PNG')
    return m
