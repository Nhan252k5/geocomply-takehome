"""Draw the three figures used in writeup/report.md.

Run from the repository root:  python writeup/figures/make_figures.py
Writes, in writeup/figures/:
  connections.svg  network of customers and the entities they share (Part 1.2)
  timeline.svg     every use of the shared device, and which rule flags it (Part 2)
  agent_flow.svg   the investigation agent's flow (Part 3.2)

The first two are built from data/ with the tested functions in src/: nothing is typed in.
"""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.load import load_customers, load_transactions  # noqa: E402

OUT = Path(__file__).resolve().parent
plt.rcParams.update({"font.family": ["Calibri", "Arial", "DejaVu Sans"], "font.size": 9,
                     "svg.fonttype": "path"})

TEXT, TEXT_2, BORDER = "#191919", "#666666", "#9c9c9c"
CUSTOMER_COLOR = {"Thao": "#257de0", "Lan": "#f47230", "Minh": "#00b894"}   # validated, slots 1-3
# Evidence strength is shown by line style (works in black and white), not by colour.
STRENGTH = {"strong": dict(ls="-", lw=2.6, color=TEXT),
            "medium": dict(ls=(0, (5, 3)), lw=1.6, color=TEXT),
            "weak": dict(ls=(0, (1, 2.5)), lw=1.4, color=TEXT_2)}


def ids(txns):
    """[17, 18, 19, 20] -> '#17–#20'; [2, 5, 8] -> '#2, #5, #8'."""
    txns = sorted(txns)
    parts, start = [], txns[0]
    for prev, cur in zip(txns, txns[1:] + [None]):
        if cur != prev + 1:
            parts.append(f"#{start}" if start == prev else f"#{start}–#{prev}")
            start = cur
    return ", ".join(parts)


def shared_entities(tx):
    """Entities seen on more than one customer, with the transactions on each side.

    An IP prefix is listed only when the customers do not already share the exact IP,
    so one link is not drawn twice.
    """
    tx = tx.copy()
    tx["gps_point"] = tx["latitude"].round(2).astype(str) + ", " + tx["longitude"].round(2).astype(str)
    tx["ip_prefix"] = tx["ip_address"].str.extract(r"^(\d+\.\d+\.\d+)")[0].str[:-1] + "x"
    exact_ip_pairs = {frozenset(g["customer"]) for _, g in tx.groupby("ip_address") if g["customer"].nunique() > 1}
    found = []
    for column, strength in [("device_id", "strong"), ("gps_point", "medium"),
                             ("ip_prefix", "weak"), ("ip_address", "weak")]:
        for value, g in tx.groupby(column):
            customers = frozenset(g["customer"])
            if len(customers) < 2:
                continue
            if column == "ip_prefix" and customers in exact_ip_pairs:
                continue
            if column == "device_id":
                label = f"Same device\n{value}"
            elif column == "gps_point":
                place = "White House, " if value.startswith("38.9") else ""
                label = f"Same GPS point\n{place}likely spoofed"
            elif column == "ip_prefix":
                label = f"Similar IPs {value}\nno ownership data"
            else:
                label = f"Same IP\n{value}"
            links = {c: list(gc["txn_id"]) for c, gc in g.groupby("customer")}
            found.append(dict(label=label, strength=strength, links=links))
    return found


def node_box(ax, xy, text, w, h, face="white", edge=BORDER, lw=1.0, bold=False, size=8.5):
    x, y = xy
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.06",
                                fc=face, ec=edge, lw=lw, zorder=3))
    ax.text(x, y, text, ha="center", va="center", fontsize=size, color=TEXT,
            fontweight="bold" if bold else "normal", zorder=4, linespacing=1.15)


def edge_label(ax, xy, text, color=TEXT, size=7.5):
    ax.text(*xy, text, ha="center", va="center", fontsize=size, color=color,
            bbox=dict(fc="white", ec="none", pad=0.5), zorder=2)


def tint(hex_color, amount=0.88):
    """Mix a colour with white: a light fill that keeps the hue."""
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return "#{:02x}{:02x}{:02x}".format(*(round(c + (255 - c) * amount) for c in (r, g, b)))


def card(ax, xy, w, h, title, subtitle, color, sub_color=TEXT_2, title_size=12):
    x, y = xy
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.15",
                                fc=tint(color), ec=color, lw=1.4, zorder=3))
    ax.text(x, y + h * 0.16, title, ha="center", va="center", fontsize=title_size, fontweight="bold",
            color=TEXT, zorder=4)
    ax.text(x, y - h * 0.22, subtitle, ha="center", va="center", fontsize=8.5, color=sub_color, zorder=4)


def connections_figure(tx):
    """Simple network: Thao and Lan joined by one device (strong); Minh joined only by one IP (weak)."""
    ents = shared_entities(tx)
    device = next(e for e in ents if e["strength"] == "strong")
    same_ip = next(e for e in ents if e["label"].startswith("Same IP"))
    device_id = device["label"].split("\n")[1]

    fig, ax = plt.subplots(figsize=(5.0, 3.0))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
    strong = dict(color=TEXT, lw=2.6, solid_capstyle="round", zorder=1)
    weak = dict(color=TEXT_2, lw=1.4, ls=(0, (3, 2.5)), zorder=1)

    thao, lan, dev, minh = (2.2, 4.8), (7.8, 4.8), (5.0, 2.75), (2.2, 0.85)
    ax.plot([thao[0] + 1.0, dev[0] - 0.6], [thao[1] - 0.6, dev[1] + 0.5], **strong)
    ax.plot([lan[0] - 1.0, dev[0] + 0.6], [lan[1] - 0.6, dev[1] + 0.5], **strong)
    ax.plot([thao[0], minh[0]], [thao[1] - 0.6, minh[1] + 0.55], **weak)
    edge_label(ax, (3.8, 3.75), ids(device["links"]["Thao"]), size=8.5)
    edge_label(ax, (6.2, 3.75), ids(device["links"]["Lan"]), size=8.5)
    edge_label(ax, (minh[0], 2.85), f"Same IP\n{ids(same_ip['links']['Thao'])} ↔ {ids(same_ip['links']['Minh'])}",
               color=TEXT_2, size=7.5)

    card(ax, thao, 3.7, 1.2, "Thao", "Reported unknown charges", CUSTOMER_COLOR["Thao"])
    card(ax, lan, 3.7, 1.2, "Lan", "Disputed #20", CUSTOMER_COLOR["Lan"])
    card(ax, dev, 3.3, 1.0, "Shared device", device_id, "#666666", title_size=10)
    card(ax, minh, 3.7, 1.1, "Minh", "Likely legitimate", CUSTOMER_COLOR["Minh"])

    ax.legend(handles=[Line2D([0], [0], **{k: v for k, v in strong.items() if k != "zorder"}, label="Strong evidence"),
                       Line2D([0], [0], **{k: v for k, v in weak.items() if k != "zorder"}, label="Weak evidence")],
              loc="lower right", bbox_to_anchor=(1.0, 0.0), frameon=False, fontsize=7.5, handlelength=2.5)
    fig.savefig(OUT / "connections.svg", bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


def arrow(ax, a, b, color=TEXT, dashed=False, rad=0.0):
    ax.annotate("", xy=b, xytext=a, zorder=1,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.0, mutation_scale=8,
                                ls=(0, (4, 2)) if dashed else "-", shrinkA=0, shrinkB=0,
                                connectionstyle=f"arc3,rad={rad}"))


def agent_flow_figure():
    """Main path left to right; every escalation (dashed) goes to needs_human; a person always decides."""
    fig, ax = plt.subplots(figsize=(7.08, 1.55))
    ax.set_xlim(0, 14.15); ax.set_ylim(0, 3.1); ax.set_aspect("equal"); ax.axis("off")
    top, low, w, h = 2.45, 0.42, 1.72, 1.2
    steps = [  # (text, is_check)
        ("Dispute\ntxn, customer,\nstatement", False),
        ("Inputs\ncomplete?", True),
        ("Tools: code\ncomputes\nevery fact", False),
        ("Tool failed or\nkey field\ninvalid?", True),
        ("LLM drafts;\neach claim\ncites a tool", False),
        ("Grounding\ncheck in code\n(retry once)", True),
        ("Conflict, low\nconfidence, or\nstatement vs\ndata?", True),
    ]
    xs = [0.95 + 2.0 * i for i in range(len(steps))]
    for x, (text, check) in zip(xs, steps):
        node_box(ax, (x, top), text, w, h, face="#f2f2f2" if check else "white",
                 edge=TEXT if check else BORDER, size=6.8)
    for x0, x1 in zip(xs, xs[1:]):
        arrow(ax, (x0 + w / 2, top), (x1 - w / 2, top))

    human_x, analyst_x, summary_x = xs[3], 9.95, xs[6]
    node_box(ax, (human_x, low), "needs_human", 1.9, 0.72, face="#f2f2f2", edge=TEXT, bold=True, size=7.5)
    node_box(ax, (analyst_x, low), "Analyst decides\n(agent never acts)", 2.3, 0.72, edge=TEXT, lw=1.6,
             bold=True, size=7)
    node_box(ax, (summary_x, low), "Summary +\nrecommended action", 2.2, 0.72, size=6.8)

    bottom, target_top = top - h / 2, low + 0.36
    escalations = [(xs[1], human_x - 0.7, "no"), (xs[3], human_x, "yes"),
                   (xs[5], human_x + 0.55, "fails twice"), (xs[6] - 0.45, human_x + 0.9, "yes")]
    for i, (x, tx_, label) in enumerate(escalations):
        arrow(ax, (x, bottom), (tx_, target_top), color=TEXT_2, dashed=True)
        t = 0.3 if i < 2 else 0.14          # the two right-hand arrows run close together
        lx, ly = x + (tx_ - x) * t, bottom + (target_top - bottom) * t
        edge_label(ax, (lx, ly), label, color=TEXT_2, size=6.8)
    arrow(ax, (xs[6] + 0.3, bottom), (summary_x + 0.3, target_top))
    edge_label(ax, (xs[6] + 0.3, (bottom + target_top) / 2), "no", color=TEXT_2, size=6.8)
    arrow(ax, (human_x + 0.95, low), (analyst_x - 1.15, low))
    arrow(ax, (summary_x - 1.1, low), (analyst_x + 1.15, low))
    fig.savefig(OUT / "agent_flow.svg", bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


def timeline_figure(tx, usual_devices):
    """The 19-minute sequence on the shared device: who, how much, when; and which rule fires."""
    from src.signals import rule_b_flag, shared_device_flag

    tx = tx.assign(shared=shared_device_flag(tx), rule_b=rule_b_flag(tx, usual_devices))
    dev = tx[tx["device_id"] == "A8:20:66:58:8D:41"]
    day = dev["time_gmt7"].dt.date.max()
    seq = dev[dev["time_gmt7"].dt.date == day].sort_values("time_gmt7")
    t0, t1 = seq["time_gmt7"].min(), seq["time_gmt7"].max()
    minutes = int((t1 - t0).total_seconds() // 60)

    fig, ax = plt.subplots(figsize=(7.0, 2.55))
    ax.set_xlim(-1.5, minutes + 1.5); ax.set_ylim(-3.3, 2.5); ax.axis("off")
    ax.plot([0, minutes], [0, 0], color=BORDER, lw=1.6, zorder=1)
    disputed_color = "#ec4647"
    for i, (_, r) in enumerate(seq.iterrows()):
        x = (r["time_gmt7"] - t0).total_seconds() / 60
        disputed = r["txn_id"] == 20
        color = disputed_color if disputed else CUSTOMER_COLOR[r["customer"]]
        ax.scatter([x], [0], s=150 if disputed else 80, color=color, edgecolor="white", linewidth=1.5, zorder=3)
        up = i % 2 == 0
        y = 0.75 if up else -0.75
        ax.plot([x, x], [0.18 if up else -0.18, y], color=disputed_color if disputed else BORDER,
                lw=0.9, ls=(0, (2, 2)), zorder=0)
        amount = r["amount_vnd"]
        amount_txt = f"{amount / 1e6:.1f}M" if amount >= 1e6 else f"{amount / 1e3:.0f}k"
        lines = [(f"#{r['txn_id']} · {r['customer']}", 9.5, "bold", TEXT),
                 (amount_txt + (" · disputed" if disputed else ""), 8.5, "bold" if disputed else "normal",
                  disputed_color if disputed else TEXT),
                 (r["time_gmt7"].strftime("%H:%M"), 8, "normal", TEXT_2)]
        if up:
            lines = lines[::-1]
        for k, (text, size, weight, c) in enumerate(lines):
            yy = y + (0.42 * k if up else -0.42 * k)
            ax.text(x, yy, text, ha="center", va="bottom" if up else "top", fontsize=size,
                    fontweight=weight, color=c)

    yb = -2.35
    ax.plot([0, 0, minutes, minutes], [yb + 0.15, yb, yb, yb + 0.15], color=TEXT_2, lw=1)
    ax.text(minutes / 2, yb - 0.12, f"{minutes}-minute sequence, {day:%b %d} (GMT+7)  ·  {len(seq)} transactions  ·  "
            f"{seq['amount_vnd'].sum() / 1e6:.2f}M VND", ha="center", va="top", fontsize=8.5, color=TEXT)
    n_shared, n_b = int(seq["shared"].sum()), int(seq["rule_b"].sum())
    ax.text(minutes / 2, yb - 0.62, f"Shared-device signal flags {n_shared} of {len(seq)}; Rule B flags "
            f"{'none' if n_b == 0 else n_b}.  Three small charges suggest possible card testing.",
            ha="center", va="top", fontsize=7.5, color=TEXT_2)
    fig.savefig(OUT / "timeline.svg", bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


if __name__ == "__main__":
    tx = load_transactions(ROOT / "data" / "transactions.csv")
    for e in shared_entities(tx):
        print(e["strength"], e["label"].replace("\n", " "), {c: ids(t) for c, t in e["links"].items()})
    customers = load_customers(ROOT / "data" / "customers.csv")
    connections_figure(tx)
    timeline_figure(tx, dict(zip(customers["customer"], customers["usual_device"])))
    agent_flow_figure()
    print("wrote connections.svg, timeline.svg and agent_flow.svg to", OUT)
