import re, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

RESULTS_DIR = "/opt/gem5_ilp_assignment/results"

def extract_stat(filepath, pattern):
    """Extract first numeric value matching a regex pattern on the line."""
    try:
        with open(filepath, 'r') as f:
            for line in f:
                if re.search(pattern, line):
                    parts = line.split()
                    for p in parts:
                        try:
                            return float(p)
                        except ValueError:
                            continue
    except FileNotFoundError:
        print(f"WARNING: {filepath} not found.")
    return None

configs = {
    "In-Order\n(Default BP)":     "stats_inorder.txt",
    "In-Order\n(Larger Cache)":   "stats_branchpred.txt",
    "Superscalar\nO3 (default)":  "stats_superscalar.txt",
    "SMT 2-thread\nO3":           "stats_smt.txt",
}

labels  = list(configs.keys())
colors  = ['#4C72B0', '#DD8452', '#55A868', '#C44E52']

# ── Collect IPC ───────────────────────────────────────────────────────────────
ipc = {}
cycles = {}
insts = {}
for label, fname in configs.items():
    fpath = os.path.join(RESULTS_DIR, fname)
    ipc[label]    = extract_stat(fpath, r'system\.cpu\.ipc\b')
    cycles[label] = extract_stat(fpath, r'system\.cpu\.numCycles\b')
    insts[label]  = extract_stat(fpath, r'system\.cpu\.committedInsts\b')

# ── Print table ───────────────────────────────────────────────────────────────
print("\n" + "="*65)
print(f"{'gem5 ILP Simulation Results':^65}")
print("="*65)
print(f"{'Configuration':<30} {'IPC':>8} {'Cycles':>12} {'Insts':>12}")
print("-"*65)
for label in labels:
    clean = label.replace('\n', ' ')
    ipc_s = f"{ipc[label]:.6f}" if ipc[label] else "N/A"
    cyc_s = f"{int(cycles[label]):,}" if cycles[label] else "N/A"
    ins_s = f"{int(insts[label]):,}" if insts[label] else "N/A"
    print(f"{clean:<30} {ipc_s:>8} {cyc_s:>12} {ins_s:>12}")
print("="*65)

# ── Speedup relative to config 1 ─────────────────────────────────────────────
baseline_ipc = ipc[labels[0]]
speedups = []
for label in labels:
    v = ipc[label]
    speedups.append(v / baseline_ipc if (v and baseline_ipc) else 0)

print("\nSpeedup relative to Config 1 (In-Order default):")
for label, sp in zip(labels, speedups):
    print(f"  {label.replace(chr(10),' '):<35} {sp:.3f}x")

# ── Figure 1: IPC bar chart ───────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(11, 6))
ipc_vals = [ipc[k] if ipc[k] else 0 for k in labels]
bars = ax.bar(labels, ipc_vals, color=colors, width=0.5,
              edgecolor='black', linewidth=0.8)
ax.set_title("IPC Comparison Across ILP Configurations\n(gem5 RISCV, v25.1)",
             fontsize=14, fontweight='bold', pad=15)
ax.set_xlabel("CPU Configuration", fontsize=12)
ax.set_ylabel("Instructions Per Cycle (IPC)", fontsize=12)
ax.set_ylim(0, max(ipc_vals) * 1.30)
for bar, val in zip(bars, ipc_vals):
    ax.text(bar.get_x() + bar.get_width()/2,
            bar.get_height() + 0.01,
            f"{val:.4f}", ha='center', va='bottom',
            fontsize=11, fontweight='bold')
ax.yaxis.set_minor_locator(ticker.AutoMinorLocator())
ax.grid(axis='y', linestyle='--', alpha=0.4)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
out1 = os.path.join(RESULTS_DIR, "fig1_ipc_comparison.png")
plt.savefig(out1, dpi=150)
print(f"\nSaved: {out1}")
plt.close()

# ── Figure 2: Speedup bar chart ───────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(11, 6))
bars = ax.bar(labels, speedups, color=colors, width=0.5,
              edgecolor='black', linewidth=0.8)
ax.axhline(y=1.0, color='red', linestyle='--', linewidth=1.5,
           label='Baseline (Config 1 = 1.0×)')
ax.set_title("Relative Speedup vs. In-Order Baseline\n(gem5 RISCV, v25.1)",
             fontsize=14, fontweight='bold', pad=15)
ax.set_xlabel("CPU Configuration", fontsize=12)
ax.set_ylabel("Speedup (×)", fontsize=12)
ax.set_ylim(0, max(speedups) * 1.30)
for bar, val in zip(bars, speedups):
    ax.text(bar.get_x() + bar.get_width()/2,
            bar.get_height() + 0.02,
            f"{val:.2f}×", ha='center', va='bottom',
            fontsize=11, fontweight='bold')
ax.legend(fontsize=10)
ax.yaxis.set_minor_locator(ticker.AutoMinorLocator())
ax.grid(axis='y', linestyle='--', alpha=0.4)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
out2 = os.path.join(RESULTS_DIR, "fig2_speedup.png")
plt.savefig(out2, dpi=150)
print(f"Saved: {out2}")
plt.close()

# ── Figure 3: Cycles comparison ───────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(11, 6))
cyc_vals = [cycles[k] if cycles[k] else 0 for k in labels]
bars = ax.bar(labels, cyc_vals, color=colors, width=0.5,
              edgecolor='black', linewidth=0.8)
ax.set_title("Total Cycles to Complete Workload\n(gem5 RISCV, v25.1)",
             fontsize=14, fontweight='bold', pad=15)
ax.set_xlabel("CPU Configuration", fontsize=12)
ax.set_ylabel("Total Cycles", fontsize=12)
ax.set_ylim(0, max(cyc_vals) * 1.25)
for bar, val in zip(bars, cyc_vals):
    ax.text(bar.get_x() + bar.get_width()/2,
            bar.get_height() + max(cyc_vals)*0.01,
            f"{int(val):,}", ha='center', va='bottom',
            fontsize=10, fontweight='bold')
ax.yaxis.set_major_formatter(ticker.FuncFormatter(
    lambda x, _: f'{int(x):,}'))
ax.yaxis.set_minor_locator(ticker.AutoMinorLocator())
ax.grid(axis='y', linestyle='--', alpha=0.4)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
out3 = os.path.join(RESULTS_DIR, "fig3_cycles.png")
plt.savefig(out3, dpi=150)
print(f"Saved: {out3}")
plt.close()

# ── Figure 4: All three metrics normalized (0–1 scale) ───────────────────────
import numpy as np
fig, ax = plt.subplots(figsize=(12, 6))
x = np.arange(len(labels))
w = 0.25

norm_ipc    = [v / max(ipc_vals)    for v in ipc_vals]
norm_speed  = [v / max(speedups)    for v in speedups]
norm_cyc_inv= [1 - v/max(cyc_vals) for v in cyc_vals]   # inverted: fewer cycles = better

b1 = ax.bar(x - w, norm_ipc,     w, label='IPC (normalised)',
            color='#4C72B0', edgecolor='black', linewidth=0.7)
b2 = ax.bar(x,     norm_speed,   w, label='Speedup (normalised)',
            color='#55A868', edgecolor='black', linewidth=0.7)
b3 = ax.bar(x + w, norm_cyc_inv, w, label='Efficiency (1 - norm. cycles)',
            color='#DD8452', edgecolor='black', linewidth=0.7)

ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=10)
ax.set_title("Normalised Performance Metrics Across Configurations\n(gem5 RISCV, v25.1)",
             fontsize=14, fontweight='bold', pad=15)
ax.set_ylabel("Normalised Score (higher = better)", fontsize=12)
ax.set_ylim(0, 1.25)
ax.legend(fontsize=10)
ax.grid(axis='y', linestyle='--', alpha=0.4)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()
out4 = os.path.join(RESULTS_DIR, "fig4_normalised_comparison.png")
plt.savefig(out4, dpi=150)
print(f"Saved: {out4}")
plt.close()

print("\nAll done. Graphs saved to:", RESULTS_DIR)
