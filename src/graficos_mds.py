"""Gráficos do MDS para o relatório de AED.
Uso: python graficos_mds.py benchmark_results.csv
Requer: matplotlib (pip install matplotlib).
"""
import argparse
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MaxNLocator

parser = argparse.ArgumentParser(description="Gerar os quatro gráficos do MDS.")
parser.add_argument("csv", type=Path, help="Ficheiro benchmark_results.csv original")
args = parser.parse_args()

# Selecionar apenas MDS, sem misturar os ensaios de demonstração ou MWDS.
with args.csv.open(newline="", encoding="utf-8-sig") as f:
    rows = [r for r in csv.DictReader(f) if r["IsWeighted"] == "0"]

scaling = sorted((r for r in rows if r["Topology"] == "ER_Scaling"), key=lambda r: int(r["V"]))
density = sorted((r for r in rows if r["Topology"] == "ER_Density"), key=lambda r: float(r["EdgeProb"]))
if not scaling or not density:
    raise ValueError("Não foram encontrados os ensaios ER_Scaling e ER_Density do MDS.")

v = [int(r["V"]) for r in scaling]
p = [float(r["EdgeProb"]) for r in density]

plt.style.use("default")

blue = "#506C82"
green = "#718671"
taupe = "#8B8177"
fig, axes = plt.subplots(2, 2, figsize=(8.4, 5.2), layout="constrained")
a, b, c, d = axes.flat

def pt_decimal(x, _):
    return f"{x:g}".replace(".", ",")

def style(ax, title, xlabel, ylabel):
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)

# Escalabilidade: os tempos mantêm as unidades originais (ms).
a.plot(v, [float(r["TimeMS"]) for r in scaling], "o-", color=blue,
       linewidth=1.5, markersize=3.5)
a.set_yscale("log")
a.set_xticks(v[::2])
style(a, "(a) Tempo de execução", "Número de vértices", "Tempo (ms)")

# Contadores da procura exaustiva: permitir comparar subconjuntos e verificações.
for key, label, col, mark in [
    ("SubsetsGenerated", "Subconjuntos", blue, "o"),
    ("VertexChecks", "Vértices", green, "s"),
    ("NeighborChecks", "Vizinhos", taupe, "^"),
]:
    b.plot(v, [int(r[key]) for r in scaling], marker=mark, color=col,
           linewidth=1.25, markersize=3, label=label)
b.set_yscale("log")
b.set_xticks(v[::2])
style(b, "(b) Contadores de operações", "Número de vértices", "Número de operações")
b.legend(loc="upper left", fontsize=8)

# Densidade: mostrar as probabilidades testadas, não a densidade efetiva E/M.
c.plot(p, [float(r["TimeMS"]) for r in density], "o-", color=blue,
       linewidth=1.5, markersize=3.5)
c.set_xticks(p)
c.xaxis.set_major_formatter(FuncFormatter(pt_decimal))
c.set_ylim(bottom=0)
style(c, "(c) Impacto da densidade", "Probabilidade de ligação", "Tempo (ms)")

# Cardinalidade da solução mínima.
sizes = [int(r["OptSize"]) for r in density]
bars = d.bar(range(len(p)), sizes, width=0.62, color=blue)
d.set_xticks(range(len(p)), [f"{x:.2f}".replace(".", ",") for x in p])
d.set_ylim(0, max(sizes)+1.2)
d.yaxis.set_major_locator(MaxNLocator(integer=True))
d.bar_label(bars, padding=2)
style(d, "(d) Cardinalidade mínima", "Probabilidade de ligação", "Cardinalidade")

# Exportar uma única figura de quatro painéis nos dois formatos.
out = Path(__file__).resolve().parent
fig.savefig(out / "Figura_4_MDS.png", dpi=300, facecolor="white")
fig.savefig(out / "Figura_4_MDS.svg", facecolor="white")
print("Gráficos guardados:", out)
