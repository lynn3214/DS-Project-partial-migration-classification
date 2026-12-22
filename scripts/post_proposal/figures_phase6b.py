"""Render the Phase 6B figures from verified tables only."""
import json
import os
from pathlib import Path
import tempfile

from .phase6b import ROOT, CV, v, check, read

cache = tempfile.TemporaryDirectory()
os.environ.setdefault("MPLCONFIGDIR",cache.name)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np

INK="#132E42"
GREY="#425E72"
GRID="#DBE6EA"
TEAL="#00776F"
ORANGE="#B14A14"
BLUE="#215799"
LIGHT="#ABD6D0"
FIG=ROOT/"figures"
RULES=["adult_alive","adult_spring","rule20","rule25"]
LABELS=["Red Kite","American Kestrel","Skylark 20%","Skylark 25%"]
KEYS=[(r,u) for r in RULES for u in "AB"]
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":12,"text.color":INK,"axes.labelcolor":INK,
                     "xtick.color":GREY,"ytick.color":INK,"axes.spines.top":False,"axes.spines.right":False,
                     "axes.spines.left":False,"axes.spines.bottom":False,"svg.fonttype":"none",
                     "svg.hashsalt":"partial-migration-phase6b"})


def page(n,title,sub):
    fig=plt.figure(figsize=(13.5,8.2),facecolor="white")
    fig.text(.042,.94,f"PARTIAL MIGRATION     /     SUPPLEMENT {n:02d}      •      SEX AND STRUCTURAL SIZE",weight="bold",color=TEAL,fontsize=10.5)
    fig.text(.042,.87,title,weight="bold",fontsize=21)
    fig.text(.042,.816,sub,color=GREY,fontsize=12.2)
    return fig


def save(fig,name,note):
    fig.add_artist(Line2D([.042,.958],[.10,.10],transform=fig.transFigure,color=GRID))
    fig.text(.042,.045,note,color=GREY,fontsize=10.6)
    fig.savefig(FIG/(name+".svg"),metadata={"Date":None})
    fig.savefig(FIG/(name+".png"),dpi=300)
    fig.savefig(FIG/(name+".pdf"),metadata={"CreationDate":None},backend="pdf")
    plt.close(fig)


def chart(fig,rect,limits,ticks,left=True):
    ax=fig.add_axes(rect)
    ax.set_xlim(*limits)
    ax.set_ylim(7.55,-.55)
    ax.set_yticks(range(8),[f"{LABELS[i//2]}   {u}" for i,(_,u) in enumerate(KEYS)] if left else [""]*8)
    ax.set_xticks(ticks)
    ax.tick_params(length=0,pad=8,labelsize=11.4)
    ax.grid(axis="x",color=GRID,linewidth=.8)
    ax.axvline(0,color=GREY,lw=1.25,ls=(0,(4,3)))
    for j in [1.5,3.5,5.5]:
        ax.axhline(j,color=GRID,lw=1.0)
    ax.set_axisbelow(True)
    return ax


def legend(fig,extra=False):
    marks=[Line2D([],[],marker="D",color=ORANGE,markersize=7,ls="",label="Original v1"),
           Line2D([],[],marker="o",color=TEAL,markersize=8,ls="",label="Repeat mean"),
           Line2D([],[],color=TEAL,lw=2.5,label="2.5th–97.5th split percentiles")]
    if extra:
        marks.append(Line2D([],[],marker="o",color=LIGHT,markersize=5,ls="",label="One repartition"))
    fig.legend(handles=marks,loc="upper left",bbox_to_anchor=(.036,.783),
               frameon=False,ncol=len(marks),columnspacing=2,fontsize=11)


def interval(ax,i,z):
    ax.plot([z.p025*100,z.p975*100],[i,i],color=TEAL,lw=2.6,solid_capstyle="round",zorder=3)
    ax.scatter(z["mean"]*100,i,s=85,c=TEAL,edgecolors="white",lw=1,zorder=4)
    ax.scatter(z.reference*100,i-.165,s=64,c=ORANGE,edgecolors="white",marker="D",lw=.8,zorder=5)


def split_figure(summary,scores):
    fig=page(1,"The original 20% skylark gains were near the top of the split distribution",
             "LR-Both Brier skill versus training prevalence. A uses the first eligible record. B gives equal weight to each bird across years.")
    legend(fig,True)
    ax=chart(fig,[.197,.188,.465,.493],[-9,16],[-8,-4,0,4,8,12,16])
    ax.set_xticks([-8,-4,0,4,8,12,16],[f"{i}%" for i in [-8,-4,0,4,8,12,16]])
    rng=np.random.default_rng(6)
    for x,h,c in [(1.14,"Original",ORANGE),(1.35,"Mean",TEAL),(1.545,"BSS > 0",INK)]:
        ax.text(x,1.035,h,color=c,ha="center",transform=ax.transAxes,weight="bold",fontsize=11)
    for i,(rule,unit) in enumerate(KEYS):
        z=summary.loc[rule,unit,"bss"]
        vals=scores[(scores.rule==rule)&(scores.analysis==unit)].bss.to_numpy()
        ax.scatter(vals*100,i+rng.uniform(-.105,.245,len(vals)),s=12,c=LIGHT,alpha=.77,edgecolors="none")
        interval(ax,i,z)
        for x,label,c in [(1.14,f"{z.reference:+.2%}",ORANGE),(1.35,f"{z['mean']:+.2%}",TEAL),
                          (1.545,f"{int(z.positive)}/100",INK)]:
            ax.text(x,i,label,transform=ax.get_yaxis_transform(),ha="center",va="center",color=c,weight="bold",fontsize=11.6)
    save(fig,"01_split_sensitivity","Each repetition refits on a new bird partition of the same sample. Ranges show variation across splits. The original split is excluded from all 100.")


def accuracy_figure(summary):
    fig=page(2,"Classification gains depend on the metric and the study",
             "LR-Both minus prevalence at a fixed probability threshold of 0.5. Positive differences favor LR-Both. Both panels use percentage points.")
    legend(fig)
    for j,(metric,label) in enumerate([("delta_accuracy","Accuracy"),("delta_balanced_accuracy","Balanced accuracy")]):
        ax=chart(fig,[.194+j*.403,.187,.357,.455],[-8.5,21.5],[-5,0,5,10,15,20],j==0)
        ax.set_title(label,fontsize=14,loc="left",pad=13,weight="bold")
        for i,(rule,unit) in enumerate(KEYS):
            interval(ax,i,summary.loc[rule,unit,metric])
    save(fig,"02_classification_gains","A uses the first eligible record. B gives each bird equal weight. Ranges describe variation across 100 partitions of the same birds.")


def confusion_figure(ref):
    fig=page(3,"Which birds did the combined model classify correctly?",
             "Original v1 split, Analysis A. Each cell shows a bird count and the percentage within its observed class. The diagonal holds correct decisions.")
    for i,(label,rule) in enumerate(zip(LABELS,RULES)):
        ax=fig.add_axes([.085+(i%2)*.48,.474-(i//2)*.344,.395,.311])
        ax.set_xlim(-.4,2.94)
        ax.set_ylim(2.59,-.76)
        ax.axis("off")
        z=ref.loc[rule,"A","LR-Both"]
        ax.text(-.31,-.47,f"{label}   ·   {int(z.birds)} birds",fontsize=13.6,weight="bold")
        for j,key in enumerate(["Migrant","Resident"]):
            ax.text(.34+j*.9,-.1,"Predict "+key,fontsize=10,ha="center",color=GREY)
            ax.text(-.12,.45+j*.95,key,fontsize=10.5,ha="right",va="center")
        mat=np.array([[z.tp,z.fn],[z.fp,z.tn]])
        for (a,b),val in np.ndenumerate(mat):
            prop=val/mat[a].sum()
            x,y=b*.9-.08,a*.95
            c=TEAL if a==b else "#E7EEF2"
            ax.add_patch(Rectangle((x,y),.86,.9,facecolor=c))
            ax.text(x+.43,y+.33,str(int(val)),va="center",ha="center",weight="bold",fontsize=16,
                    color="white" if a==b else INK)
            ax.text(x+.43,y+.67,f"{prop:.1%}",va="center",ha="center",fontsize=10.6,
                    color="white" if a==b else GREY)
        for j,(cap,value) in enumerate([("Accuracy",z.accuracy),("Balanced accuracy",z.balanced_accuracy)]):
            ax.text(1.85,.27+j*.94,cap,color=GREY,fontsize=10)
            ax.text(1.85,.67+j*.94,f"{value:.1%}",color=BLUE,fontsize=15,weight="bold")
        base=ref.loc[rule,"A","Prevalence"]
        ax.text(-.31,2.18,f"Baseline   {base.accuracy:.1%} accuracy   /   {base.balanced_accuracy:.1%} balanced accuracy",fontsize=10.2,color=GREY)
    save(fig,"03_confusion_matrices","Rows show observed study labels. Columns show predicted status at 0.5. The two skylark rules share birds and describe one study system.")


if __name__=="__main__":
    verified=json.loads((ROOT/"verification.json").read_text())
    check(verified["status"]=="PASS","Verify first")
    for file,digest in verified["files"].items():
        check(v.sha(file)==digest,"Changed "+file)
    def focus(df):
        return df[(df.model=="LR-Both")&(df.weight=="bird")]
    data=focus(read(ROOT/"tables/split_sensitivity.csv")).set_index(["rule","analysis","metric"]).sort_index()
    preds=focus(read(CV/"scores.csv"))
    ref=read(ROOT/"classification_metrics/v1_scores.csv")
    FIG.mkdir(exist_ok=True)
    split_figure(data,preds)
    accuracy_figure(data)
    confusion_figure(ref[ref.weight=="bird"].set_index(["rule","analysis","model"]))
    print("Rendered three figures in PNG, SVG and PDF.")

