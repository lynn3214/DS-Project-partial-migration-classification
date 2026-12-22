"""Rebuild six English figures only after numerical reconciliation."""
import hashlib
import json
import os
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as cache:
    os.environ.setdefault("MPLCONFIGDIR",cache)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import PercentFormatter
    import numpy as np
    import pandas as pd

ROOT = Path("reports/formal_experiments/v1")
OUT = ROOT/"figures"
LABELS = ["Red Kite", "American Kestrel", "Skylark 20%", "Skylark 25%"]
RULES = ["adult_alive","adult_spring","rule20","rule25"]
INK, GREY, GRID = "#142D43","#425D70","#DDE6EC"
BLUE, TEAL, ORANGE, PURPLE = "#2257A0","#00776F","#B94A13","#7044A1"
COLORS = {"LR-Sex":BLUE,"LR-Size":ORANGE,"LR-Both":TEAL,"RF":PURPLE}
NOTE = "Intervals use the 2.5th and 97.5th percentiles of 2,000 paired bird resamples with predictions held fixed."
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":12,"text.color":INK,"axes.labelcolor":INK,
                     "xtick.color":GREY,"ytick.color":INK,"axes.spines.top":False,"axes.spines.right":False,
                     "axes.spines.left":False,"axes.spines.bottom":False,"svg.fonttype":"none",
                     "svg.hashsalt":"migration-v1","axes.unicode_minus":True})


def canvas(n,title,sub):
    fig = plt.figure(figsize=(12.8,7.2),facecolor="white")
    fig.text(.05,.927,f"PARTIAL MIGRATION    /    {n:02d}      •      RETROSPECTIVE CLASSIFICATION",
             color=TEAL,fontsize=10,weight="bold")
    fig.text(.05,.846,title,fontsize=21,weight="bold")
    fig.text(.05,.792,sub,color=GREY,fontsize=12)
    return fig


def finish(fig,name,note=NOTE):
    fig.add_artist(Line2D([.05,.95],[.107,.107],transform=fig.transFigure,color=GRID))
    fig.text(.05,.052,note,color=GREY,fontsize=10.7)
    fig.savefig(OUT/(name+".svg"),metadata={"Date":None})
    fig.savefig(OUT/(name+".png"),dpi=300)
    plt.close(fig)


def axes(fig,rect,labels,limits,ticks,percent=True):
    ax=fig.add_axes(rect)
    ax.set_yticks(range(len(labels)),labels,fontsize=12)
    ax.set_ylim(len(labels)-.5,-.5)
    ax.set_xticks(ticks)
    ax.set_xlim(*limits)
    if percent:
        ax.xaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    ax.tick_params(length=0,pad=9)
    ax.grid(axis="x",color=GRID,linewidth=.9)
    ax.axvline(0,color=GREY,linewidth=1.3,ls="--")
    for i in range(len(labels)-1):
        ax.axhline(i+.5,color=GRID,lw=.7)
    ax.set_axisbelow(True)
    return ax


def interval(ax,y,row,color,metric="bss",marker="o"):
    x,lo,hi = [row[metric+suffix] for suffix in ["","_lo","_hi"]]
    ax.plot([lo,hi],[y,y],color=color,lw=2.15,solid_capstyle="round")
    ax.scatter([x],[y],s=72,marker=marker,color=color,edgecolors="white",linewidths=.85,zorder=4)


def legend(fig,entries,x=.05,y=.745):
    handles=[Line2D([],[],marker=m,label=label,ls="",color=c,markersize=8) for label,c,m in entries]
    fig.legend(handles=handles,ncol=len(entries),frameon=False,loc="upper left",
               bbox_to_anchor=(x,y),handletextpad=.25,columnspacing=2,borderaxespad=0,fontsize=11)


def get(i,unit,model="LR-Both",mode="bird"):
    return data.loc[(RULES[i],unit,mode,model)]


def overview():
    fig=canvas(1,"The clearest gains occur in skylarks",
               "Brier skill relative to training prevalence, with equal weight per bird. Positive values indicate lower probability error.")
    legend(fig,[(model,color,"o") for model,color in COLORS.items()],x=.195,y=.748)
    for j,(unit,title) in enumerate([("A","A   Earliest eligible record"),("B","B   All eligible years")]):
        ax=axes(fig,[.196+j*.396,.202,.355,.425],LABELS if j==0 else [""]*4,
                [-.33,.28],np.arange(-3,3)*.1)
        ax.set_title(title,loc="left",pad=10,fontsize=13,weight="bold")
        for i in range(4):
            for offset,(model,color) in zip([-.30,-.10,.10,.30],COLORS.items()):
                interval(ax,i+offset,get(i,unit,model),color)
        ax.tick_params(axis="x",labelsize=10)
    finish(fig,"01_cross_system")


def pair_chart(n,title,sub,rows,entries,limits,ticks,name,note):
    fig=canvas(n,title,sub)
    legend(fig,entries,x=.246)
    ax=axes(fig,[.25,.205,.485,.46],[row[0] for row in rows],limits,ticks)
    for col,(_,color,_) in enumerate(entries):
        fig.text(.804+.103*col,.69,["First","Second"][col] if n==0 else
                 (["A","B"] if n==2 else ["Bird","Record"])[col],color=color,weight="bold",ha="center")
    for i,(_,a,b) in enumerate(rows):
        ax.plot([a,b],[i-.105,i+.105],color="#9CB1BF",lw=2)
        for col,value in enumerate([a,b]):
            _,c,m=entries[col]
            ax.scatter(value,i+[-.105,.105][col],s=88,c=c,marker=m,edgecolors="white",zorder=3)
            ax.text(1.142+.212*col,i,f"{value:+.2%}",color=c,ha="center",va="center",
                    transform=ax.get_yaxis_transform(),weight="bold")
    finish(fig,name,note)


def units():
    rows=[(label,get(i,"A").bss,get(i,"B").bss) for i,label in enumerate(LABELS)]
    pair_chart(2,"The combined model gains most under the 20% rule in both analyses",
               "LR-Both Brier skill relative to training prevalence. Both analyses weight birds equally and use aligned folds.",
               rows,[("A   Earliest eligible record",BLUE,"o"),("B   All eligible years",TEAL,"D")],
               [-.025,.152],[-.02,0,.03,.06,.09,.12,.15],"02_analysis_units",
               "Point estimates only. A and B use the same birds within each rule. Additional years change both training and evaluation.")


def weighting():
    rows=[]
    for i,label in enumerate(LABELS):
        for model in ["LR-Size","LR-Both"]:
            rows.append((f"{label}   /   {model}",get(i,"B",model).bss,get(i,"B",model,"record").bss))
    pair_chart(3,"The scoring weights matter most for skylark size",
               "Analysis B Brier skill relative to training prevalence. Each pair uses exactly the same out-of-fold predictions.",
               rows,[("Equal weight per bird",TEAL,"D"),("Equal weight per record",ORANGE,"o")],
               [-.02,.15],[-.02,0,.03,.06,.09,.12,.15],"03_weighting",
               "Point estimates only. Records from frequently observed birds have more influence under record weighting. No models were refitted.")


def threshold():
    fig=canvas(4,"Skylark gains shrink when the eligible sample expands",
               "LR-Both Brier skill relative to training prevalence. Equal weight per bird. Both thresholds use separate grouped folds.")
    rows=[(u,i) for u in ["A","B"] for i in [2,3]]
    labels=[f"{u}    /    {LABELS[i]}" for u,i in rows]
    ax=axes(fig,[.20,.207,.505,.485],labels,[-.1,.27],np.arange(-2,6)*.05)
    fig.text(.744,.717,"BIRDS  /  RECORDS",color=GREY,fontsize=10,weight="bold")
    fig.text(.906,.717,"SKILL",color=GREY,fontsize=10,weight="bold")
    for j,(u,i) in enumerate(rows):
        row=get(i,u)
        c=TEAL if i==2 else BLUE
        interval(ax,j,row,c)
        for x,t in [(1.17,f"{int(row.birds)}  /  {int(row.records)}"),(1.425,f"{row.bss:+.2%}")]:
            ax.text(x,j,t,ha="center",va="center",color=c,weight="bold",transform=ax.get_yaxis_transform())
    fig.text(.20,.742,"A   Earliest eligible record      •      B   All eligible years",fontsize=11,color=GREY)
    finish(fig,"04_threshold","Conditional 95% bootstrap intervals. All 106 shared records agree. The 25% rule adds 14 birds and changes fold membership.")


def forest():
    fig=canvas(5,"The fixed forest adds no gain over combined logistic regression",
               "Brier score of LR-Both minus Brier score of RF. Positive values favor the forest. Equal weight per bird.")
    legend(fig,[("A   Earliest eligible record",BLUE,"o"),("B   All eligible years",TEAL,"D")],x=.19)
    ax=axes(fig,[.194,.21,.56,.45],LABELS,[-.085,.021],[-.08,-.06,-.04,-.02,0,.02],False)
    for i in range(4):
        for unit,offset,c,m in [("A",-.15,BLUE,"o"),("B",.15,TEAL,"D")]:
            r=get(i,unit,"RF")
            interval(ax,i+offset,r,c,"rf_gain",m)
            ax.text(1.17,i+offset,f"{unit}     {r.rf_gain:+.4f}",color=c,weight="bold",
                    transform=ax.get_yaxis_transform(),va="center",ha="center")
    finish(fig,"05_rf_vs_lr")


def kites():
    fig=canvas(6,"Later Red Kite records contain a smaller migrant share",
               "Observed adult labels. Of 180 birds, 109 contribute later records and 36 have both labels across eligible years.")
    d=pd.read_csv(ROOT/"frozen/samples.csv").query("system=='RedKite' and analysis=='B'").sort_values(["bird","year"])
    later=d.bird.duplicated()
    a,b=d.loc[~later,"y"],d.loc[later,"y"]
    ax=fig.add_axes([.245,.205,.65,.50])
    values=[a.mean(),b.mean(),d.groupby("bird").y.mean().mean(),d.y.mean()]
    labels=["A   First eligible","Later records only","B   Equal per bird","B   Equal per record"]
    ax.barh(range(4),values,color=[BLUE,BLUE,TEAL,ORANGE],height=.49)
    ax.set_yticks(range(4),labels)
    ax.set_xlim(0,1)
    ax.set_ylim(3.6,-.6)
    ax.set_xticks(np.linspace(0,1,6))
    ax.xaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    ax.grid(axis="x",color=GRID)
    ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=9)
    ax.axhline(1.5,color=GRID)
    for i,(v,desc) in enumerate(zip(values,[f"{a.sum()} / {len(a)}",f"{b.sum()} / {len(b)}",
                                              f"{d.bird.nunique()} bird means",f"{d.y.sum()} / {len(d)}"])):
        ax.text(v+.018,i,f"{v:.1%}    {desc}",va="center",weight="bold")
    finish(fig,"06_kite_composition","Share classified as migrant. Differences reflect both observed label histories and unequal follow-up. No mechanism is inferred.")


if __name__=="__main__":
    verified=json.loads((ROOT/"verification.json").read_text())
    manifest=json.loads((ROOT/"freeze_manifest.json").read_text())
    if verified["status"]!="PASS":
        raise ValueError("Run independent verification first")
    for p,sha in {**verified["files"],**manifest["files"]}.items():
        if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=sha:
            raise ValueError(f"Verification invalidated by {p}")
    data=pd.read_csv(ROOT/"run/pooled.csv").set_index(["rule","analysis","weight","model"])
    OUT.mkdir(exist_ok=True)
    for draw in [overview,units,weighting,threshold,forest,kites]:
        draw()
        print("Rendered",draw.__name__)
