"""Deterministic host-side chart renderer. The model supplies the data and style choices."""
import textwrap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from matplotlib.ticker import MultipleLocator


def render_chart(path, title, kind, palette, bars, hardware=None):
    cmap = matplotlib.colormaps[palette]
    norm = Normalize(0, 10)
    horizontal = kind == 'horizontal_bar'
    n = len(bars)
    width = 12 if horizontal else max(12, n * 1.3)
    height = max(7.5, 3.2 + n * .7) if horizontal else 8.5
    fg, muted, grid = '#f3f5fa', '#a8b2c2', '#222933'
    with plt.rc_context({'text.usetex': False, 'text.parse_math': False, 'font.family': 'DejaVu Sans'}):
        fig = plt.figure(figsize=(width,height),facecolor='black')
        try:
            fig.text(.07,.945,'A U R O R A   /   B E N C H M A R K   L A B',color='#8ab8e8',fontsize=10,weight='medium')
            fig.text(.07,.885,title,color=fg,fontsize=23 if len(title)<55 else 17,weight='bold',va='center')
            fig.text(.07,.835,'Synthetic demonstration  |  Not measured model results',color=muted,fontsize=11)
            fig.text(.93,.945,f'{sum(b["status"]=="scored" for b in bars):02d} / {n:02d} SCORED',color=muted,fontsize=10,ha='right')
            ax=fig.add_axes([.29,.25,.64,.53] if horizontal else [.09,.30,.84,.48],facecolor='black')
            for spine in ax.spines.values(): spine.set_visible(False)
            ax.tick_params(colors=muted,length=0,labelsize=11)
            ax.set_axisbelow(True)
            labels=[textwrap.fill(b['label'],width=24 if horizontal else 15) for b in bars]
            for i,b in enumerate(bars):
                v=b['score']; status=b['status']
                if v is not None:
                    color=cmap(norm(v))
                    if horizontal:
                        if v: ax.barh(i,v,height=.48,color=color,zorder=3)
                        else: ax.scatter([0],[i],marker='D',s=44,color=color,edgecolor=fg,zorder=4,clip_on=False)
                        ax.text(v+.14,i,f'{v:g}',va='center',color=fg,fontsize=12,weight='bold',clip_on=False)
                    else:
                        if v: ax.bar(i,v,width=.54,color=color,zorder=3)
                        else: ax.scatter([i],[0],marker='D',s=44,color=color,edgecolor=fg,zorder=4,clip_on=False)
                        ax.text(i,v+.19,f'{v:g}',ha='center',color=fg,fontsize=11,weight='bold',clip_on=False)
                else:
                    label='UNSUPPORTED' if status=='unsupported' else 'INFRA ERROR'
                    if horizontal: ax.text(.14,i,label,va='center',color=muted,fontsize=10,weight='medium')
                    else: ax.text(i,.24,label,ha='center',va='bottom',rotation=90,color=muted,fontsize=10)
            if horizontal:
                ax.set_yticks(range(n),labels); ax.tick_params(axis='y',pad=12); ax.set_ylim(n-.5,-.5); ax.set_xlim(0,10)
                ax.xaxis.set_major_locator(MultipleLocator(2)); ax.grid(axis='x',color=grid,linewidth=.8)
                ax.set_xlabel('Score / 10',color=muted,labelpad=11)
            else:
                ax.set_xticks(range(n),labels); ax.set_xlim(-.6,n-.4); ax.set_ylim(0,10)
                ax.yaxis.set_major_locator(MultipleLocator(2)); ax.grid(axis='y',color=grid,linewidth=.8)
                ax.set_ylabel('Score / 10',color=muted,labelpad=10)
            cax=fig.add_axes([.07,.105,.36,.018]); cb=fig.colorbar(ScalarMappable(norm=norm,cmap=cmap),cax=cax,orientation='horizontal',ticks=[0,2,4,6,8,10]); cb.outline.set_visible(False); cb.ax.tick_params(colors=muted,labelsize=9,length=0)
            fig.text(.07,.141,'SCORE COLOUR SCALE',fontsize=9,color=muted,weight='medium')
            fig.text(.49,.127,'Unscored categories have no bar.',fontsize=10,color=muted)
            fig.text(.49,.098,'A diamond at zero denotes a measured zero.',fontsize=10,color=muted)
            if hardware:
                fig.text(.07,.056,hardware,fontsize=8,color=muted)
            fig.text(.07,.025,'IDEA.KODE.SOFT  /  ADA HYBRID LAB',fontsize=9,color='#8494aa')
            fig.text(.93,.025,'C7  /  TOOL-CALLING DEMO',fontsize=9,color='#8494aa',ha='right')
            with path.open('xb') as f: fig.savefig(f,format='png',dpi=150,facecolor='black')
        finally: plt.close(fig)
