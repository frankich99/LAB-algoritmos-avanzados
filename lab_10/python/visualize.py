"""Visualizaciones didácticas obligatorias paso a paso para ECC y ECDSA (Guía 10, UNSAAC)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

if __package__:
    from .public_key_lab import (
        edu_ecdsa_sign,
        edu_ecdsa_verify,
        enumerate_curve_points,
        point_add,
        point_order,
        scalar_mult,
        scalar_mult_with_stats,
    )
else:
    from public_key_lab import (
        edu_ecdsa_sign,
        edu_ecdsa_verify,
        enumerate_curve_points,
        point_add,
        point_order,
        scalar_mult,
        scalar_mult_with_stats,
    )

FIGURES_DIR = Path(__file__).resolve().parent / "figures"

_SAVE_KWARGS: dict[str, Any] = {
    "dpi": 300,
    "bbox_inches": "tight",
    "pad_inches": 0.14,
}


def _fmt_point(pt: tuple[int, int] | None) -> str:
    if pt is None:
        return "O"
    return f"({pt[0]}, {pt[1]})"


def _draw_card(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    facecolor: str,
    edgecolor: str,
    linewidth: float = 1.3,
    zorder: int = 2,
) -> FancyBboxPatch:
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.08,rounding_size=0.14",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=linewidth,
        zorder=zorder,
    )
    ax.add_patch(patch)
    return patch


def _build_trace_rows(
    steps: list[dict[str, Any]],
    p_base: tuple[int, int],
    a: int,
    b: int,
    p: int,
) -> tuple[list[list[str]], list[str], list[dict[str, Any]]]:
    """Construye filas de tabla y lista ordenada de puntos visitados desde ``steps``."""
    rows: list[list[str]] = []
    actions: list[str] = []
    visited: list[dict[str, Any]] = []
    mult = 0
    action_labels = {
        "inicializar": "Inicializar (P)",
        "doble": "Duplicar (2·acc)",
        "suma": "Sumar (+P)",
    }

    for st in steps:
        accion = str(st["accion"])
        if accion == "inicializar":
            mult = 1
        elif accion == "doble":
            mult *= 2
        elif accion == "suma":
            mult += 1
        else:
            raise ValueError(f"Acción desconocida en la traza: {accion!r}")

        after = st["punto_despues"]
        expected = scalar_mult(mult, p_base, a, p, b=b)
        if after != expected:
            raise ValueError(
                f"Inconsistencia en paso {st['paso']}: {after} != {expected} ({mult}P)"
            )

        rows.append(
            [
                str(st["paso"]),
                str(st["bit"]),
                action_labels[accion],
                _fmt_point(st["punto_antes"]),
                _fmt_point(after),
                f"{mult}P",
            ]
        )
        actions.append(accion)
        visited.append(
            {
                "paso": int(st["paso"]),
                "bit": int(st["bit"]),
                "accion": accion,
                "mult": mult,
                "punto_antes": st["punto_antes"],
                "punto_despues": after,
            }
        )

    return rows, actions, visited


def plot_13p_didactic(output_path: Path | None = None) -> Path:
    """Traza didáctica paso a paso de 13P con P=(5,1) sobre E(F_17)."""
    if output_path is None:
        output_path = FIGURES_DIR / "fig_didactica_13p.png"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    a, b, p = 2, 2, 17
    k = 13
    p_base = (5, 1)

    all_points = enumerate_curve_points(a, b, p)
    affine_points = [pt for pt in all_points if pt is not None]
    group_order = len(all_points)
    p_order = point_order(p_base, a, p, b=b)

    stats = scalar_mult_with_stats(k, p_base, a, p, b=b)
    result_point = stats["result"]
    steps = stats["steps"]
    doublings = int(stats["doublings"])
    additions = int(stats["additions"])
    total_ops = int(stats["total_ops"])
    repeated_ops = k - 1

    rows, actions, visited = _build_trace_rows(steps, p_base, a, b, p)
    bits = bin(k)[2:]

    fig = plt.figure(figsize=(16.8, 8.9))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.14, 1.0], wspace=0.14)

    # ------------------------------------------------------------------
    # Panel izquierdo: descomposición binaria, tabla dinámica y conteo
    # ------------------------------------------------------------------
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    ax1.set_title(
        "1. Descomposición binaria y traza de doble y suma",
        fontsize=12.6,
        fontweight="bold",
        pad=10,
    )

    _draw_card(ax1, 0.12, 8.92, 9.76, 0.94, facecolor="#eef4fb", edgecolor="#5b8cc7")
    ax1.text(
        0.30,
        9.62,
        f"Curva: y² ≡ x³ + {a}x + {b} (mód {p})   |   #E(F₁₇) = {group_order} puntos   |   ord(P) = {p_order}",
        fontsize=10.1,
        fontweight="bold",
        color="#1e293b",
        va="center",
    )
    ax1.text(
        0.30,
        9.18,
        f"Punto base P = {_fmt_point(p_base)}   |   Escalar k = {k} = ({bits})₂ = 2³ + 2² + 2⁰",
        fontsize=9.9,
        color="#334155",
        va="center",
    )

    # Tira de bits MSB -> LSB
    ax1.text(
        0.15,
        8.58,
        "Lectura de bits (MSB → LSB):",
        fontsize=9.8,
        fontweight="bold",
        color="#1e293b",
        va="center",
    )
    bit_descriptions = [
        ("Init: acc ← P", "#d1e7dd", "#146c43"),
        ("Doble + Suma (+P)", "#fef3c7", "#d97706"),
        ("Solo Doble", "#dbeafe", "#2563eb"),
        ("Doble + Suma (+P)", "#fef3c7", "#d97706"),
    ]
    n_bits = len(bits)
    card_w = 2.26
    gap = 0.22
    sup_map = {3: "³", 2: "²", 1: "¹", 0: "⁰"}
    for idx, ch in enumerate(bits):
        bit_val = int(ch)
        power = n_bits - 1 - idx
        bx = 0.14 + idx * (card_w + gap)
        desc, fc, ec = bit_descriptions[idx]
        _draw_card(ax1, bx, 7.22, card_w, 1.08, facecolor=fc, edgecolor=ec, linewidth=1.2)
        ax1.text(
            bx + card_w / 2,
            8.03,
            f"Bit {power} = {bit_val}  (2{sup_map.get(power, f'^{power}')})",
            ha="center",
            va="center",
            fontsize=9.5,
            fontweight="bold",
            color="#0f172a",
        )
        ax1.text(
            bx + card_w / 2,
            7.54,
            desc,
            ha="center",
            va="center",
            fontsize=8.9,
            color="#334155",
        )

    # Tabla dinámica generada desde scalar_mult_with_stats
    ax1.text(
        0.15,
        6.82,
        "Traza ejecutada dinámicamente desde scalar_mult_with_stats(13, (5, 1), 2, 17, b=2):",
        fontsize=9.6,
        fontweight="bold",
        color="#1e293b",
        va="center",
    )
    table = ax1.table(
        cellText=rows,
        colLabels=["Paso", "Bit", "Operación", "Entrada", "Acumulador", "Estado"],
        colWidths=[0.09, 0.08, 0.27, 0.18, 0.20, 0.14],
        cellLoc="center",
        loc="center",
        bbox=[0.01, 0.265, 0.98, 0.39],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(9.4)
    for (r_idx, _c_idx), cell in table.get_celld().items():
        cell.set_edgecolor("#cbd5e1")
        cell.set_linewidth(0.9)
        if r_idx == 0:
            cell.set_facecolor("#1f4e78")
            cell.set_text_props(color="white", fontweight="bold")
        else:
            act = actions[r_idx - 1]
            if r_idx == len(rows):
                cell.set_facecolor("#d1e7dd")
                cell.set_text_props(color="#052e16", fontweight="bold")
            elif act == "inicializar":
                cell.set_facecolor("#eef4fb")
            elif act == "suma":
                cell.set_facecolor("#fff7ed")
            else:
                cell.set_facecolor("#f8fafc")

    # Comparativa visual de operaciones: doble y suma vs suma repetida
    _draw_card(ax1, 0.12, 0.18, 9.76, 2.18, facecolor="#f8fafc", edgecolor="#64748b")
    ax1.text(
        0.30,
        2.06,
        f"Resultado final: {k}P = {_fmt_point(result_point)}   |   Comparativa de costo en grupo E(F₁₇)",
        fontsize=10.1,
        fontweight="bold",
        color="#0f172a",
        va="center",
    )

    bar_x0 = 3.28
    bar_max_w = 2.95
    scale = bar_max_w / repeated_ops

    # Barra doble y suma
    ax1.text(0.30, 1.46, "Doble y suma (O(log k)):", fontsize=9.3, fontweight="bold", color="#14532d", va="center", zorder=4)
    dbl_w = doublings * scale
    add_w = additions * scale
    ax1.add_patch(
        FancyBboxPatch(
            (bar_x0, 1.24),
            dbl_w,
            0.40,
            boxstyle="round,pad=0.01,rounding_size=0.06",
            facecolor="#2563eb",
            edgecolor="#1e3a8a",
            linewidth=1.0,
            zorder=4,
        )
    )
    ax1.add_patch(
        FancyBboxPatch(
            (bar_x0 + dbl_w + 0.05, 1.24),
            add_w,
            0.40,
            boxstyle="round,pad=0.01,rounding_size=0.06",
            facecolor="#d97706",
            edgecolor="#92400e",
            linewidth=1.0,
            zorder=4,
        )
    )
    ax1.text(
        bar_x0 + dbl_w + add_w + 0.18,
        1.45,
        f"{total_ops} ops ({doublings} dupl. + {additions} sumas)",
        fontsize=9.2,
        fontweight="bold",
        color="#1e293b",
        va="center",
        zorder=4,
    )

    # Barra suma repetida
    ax1.text(0.30, 0.78, "Suma repetida (k - 1):", fontsize=9.3, fontweight="bold", color="#7f1d1d", va="center", zorder=4)
    rep_w = repeated_ops * scale
    ax1.add_patch(
        FancyBboxPatch(
            (bar_x0, 0.56),
            rep_w,
            0.40,
            boxstyle="round,pad=0.01,rounding_size=0.06",
            facecolor="#fca5a5",
            edgecolor="#b91c1c",
            linewidth=1.0,
            zorder=4,
        )
    )
    savings_ratio = repeated_ops / total_ops if total_ops else 1.0
    ax1.text(
        bar_x0 + rep_w + 0.16,
        0.77,
        f"{repeated_ops} sumas ({savings_ratio:.2f}× más ops)",
        fontsize=9.2,
        fontweight="bold",
        color="#991b1b",
        va="center",
        zorder=4,
    )

    # ------------------------------------------------------------------
    # Panel derecho: plano discreto F_17 x F_17 con trayectoria
    # ------------------------------------------------------------------
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_title(
        "2. Plano discreto F₁₇ × F₁₇ y estados visitados para 13P",
        fontsize=12.6,
        fontweight="bold",
        pad=10,
    )

    visited_coords = {item["punto_despues"] for item in visited}
    other_pts = [pt for pt in affine_points if pt not in visited_coords]

    if other_pts:
        ax2.scatter(
            [pt[0] for pt in other_pts],
            [pt[1] for pt in other_pts],
            s=85,
            color="#bfdbfe",
            edgecolors="#1d4ed8",
            linewidths=1.1,
            alpha=0.9,
            zorder=2,
        )

    ax2.axhline(p / 2, color="#94a3b8", linestyle=":", linewidth=1.15, zorder=1)
    ax2.text(
        0.2,
        p / 2 + 0.32,
        "simetría y ↔ p - y",
        fontsize=8.3,
        color="#64748b",
        style="italic",
    )

    # Trayectoria dirigida paso a paso
    arc_rads = {
        2: 0.12,   # (5,1) -> (6,3)
        3: 0.10,   # (6,3) -> (10,6)
        4: -0.14,  # (10,6) -> (16,13)
        5: 0.18,   # (16,13) -> (0,11) arquea por encima de (7,11) y (10,11)
        6: -0.16,  # (0,11) -> (16,4) arquea por encima de (7,6) y (10,6)
    }
    for item in visited[1:]:
        p_from = item["punto_antes"]
        p_to = item["punto_despues"]
        if p_from is None or p_to is None:
            continue
        is_dbl = item["accion"] == "doble"
        arr_color = "#2563eb" if is_dbl else "#d97706"
        rad = arc_rads.get(item["paso"], 0.12)
        arrow = FancyArrowPatch(
            p_from,
            p_to,
            connectionstyle=f"arc3,rad={rad}",
            arrowstyle="-|>,head_length=6.5,head_width=3.8",
            color=arr_color,
            linewidth=2.0,
            shrinkA=7,
            shrinkB=8,
            alpha=0.92,
            zorder=3,
        )
        ax2.add_patch(arrow)

    # Puntos visitados resaltados
    for item in visited:
        pt = item["punto_despues"]
        if pt is None:
            continue
        paso = item["paso"]
        if paso == 1:
            color, edge, size, marker = "#16a34a", "#052e16", 190, "D"
        elif paso == len(visited):
            color, edge, size, marker = "#dc2626", "#450a0a", 270, "*"
        else:
            color, edge, size, marker = "#f59e0b", "#78350f", 160, "o"
        ax2.scatter(
            [pt[0]],
            [pt[1]],
            s=size,
            color=color,
            edgecolors=edge,
            linewidths=1.6,
            marker=marker,
            zorder=4,
        )

    # Etiquetas sin solapamiento sobre puntos ni curvas
    label_offsets: dict[int, tuple[float, float, str]] = {
        1: (3.2, -0.75, "#dcfce7"),     # P = (5, 1)
        2: (8.6, 2.35, "#fef3c7"),      # 2P = (6, 3)
        3: (11.7, 4.9, "#fef3c7"),      # 3P = (10, 6)
        4: (13.3, 15.1, "#fef3c7"),     # 6P = (16, 13)
        5: (2.4, 13.85, "#fef3c7"),     # 12P = (0, 11) despejado del arco superior
        6: (13.4, 1.45, "#fee2e2"),     # 13P = (16, 4)
    }
    edge_colors_box = {
        1: "#16a34a",
        2: "#d97706",
        3: "#d97706",
        4: "#d97706",
        5: "#d97706",
        6: "#dc2626",
    }
    for item in visited:
        pt = item["punto_despues"]
        if pt is None:
            continue
        paso = item["paso"]
        tx, ty, bg = label_offsets[paso]
        ec = edge_colors_box[paso]
        prefix = "P" if item["mult"] == 1 else f"{item['mult']}P"
        ax2.annotate(
            f"P{paso}: {prefix} = {_fmt_point(pt)}",
            xy=pt,
            xytext=(tx, ty),
            ha="center",
            va="center",
            fontsize=8.6,
            fontweight="bold",
            color="#0f172a",
            bbox=dict(boxstyle="round,pad=0.22", facecolor=bg, edgecolor=ec, linewidth=1.1),
            arrowprops=dict(arrowstyle="-", color=ec, linewidth=1.0, shrinkA=2, shrinkB=5),
            zorder=5,
        )

    ax2.set_xlim(-1.4, 18.2)
    ax2.set_ylim(-1.8, 17.8)
    ax2.set_xticks(range(0, p, 2))
    ax2.set_yticks(range(0, p, 2))
    ax2.set_xlabel("Coordenada x ∈ F₁₇", fontsize=10.3, fontweight="bold")
    ax2.set_ylabel("Coordenada y ∈ F₁₇", fontsize=10.3, fontweight="bold")
    ax2.grid(True, linestyle="--", alpha=0.35, zorder=0)

    legend_handles = [
        Line2D([0], [0], marker="o", color="w", label="Otros puntos E(F₁₇)", markerfacecolor="#bfdbfe", markeredgecolor="#1d4ed8", markersize=8),
        Line2D([0], [0], marker="D", color="w", label="Inicio P=(5,1)", markerfacecolor="#16a34a", markeredgecolor="#052e16", markersize=8),
        Line2D([0], [0], marker="o", color="w", label="Estados intermedios", markerfacecolor="#f59e0b", markeredgecolor="#78350f", markersize=8),
        Line2D([0], [0], marker="*", color="w", label="Resultado 13P=(16,4)", markerfacecolor="#dc2626", markeredgecolor="#450a0a", markersize=11),
        Line2D([0], [0], color="#2563eb", lw=2, label="Duplicación"),
        Line2D([0], [0], color="#d97706", lw=2, label="Suma (+P)"),
    ]
    ax2.legend(
        handles=legend_handles,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.105),
        ncol=3,
        fontsize=8.3,
        frameon=True,
        facecolor="#ffffff",
        edgecolor="#cbd5e1",
    )

    fig.suptitle(
        "Traza didáctica paso a paso de 13P sobre E(F₁₇) (Guía 10 — UNSAAC)",
        fontsize=14.6,
        fontweight="bold",
        y=0.98,
    )
    fig.savefig(output_path, **_SAVE_KWARGS)
    plt.close(fig)
    return output_path


def plot_ecdsa_curves_didactic(output_path: Path | None = None) -> Path:
    """Diagrama de 3 paneles: E(F_17), E(F_97) con subgrupo de G=(3,6) y ejemplo ECDSA."""
    if output_path is None:
        output_path = FIGURES_DIR / "fig_didactica_curvas_ecdsa.png"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Curva 1: E(F_17)
    a17, b17, p17 = 2, 2, 17
    pts17 = enumerate_curve_points(a17, b17, p17)
    aff17 = [pt for pt in pts17 if pt is not None]
    ord17 = len(pts17)
    p_base17 = (5, 1)
    ord_p17 = point_order(p_base17, a17, p17, b=b17)
    neg_p17 = (p_base17[0], (-p_base17[1]) % p17)
    two_p17 = scalar_mult(2, p_base17, a17, p17, b=b17)

    # Curva 2 y ECDSA: E(F_97)
    a97, b97, p97 = 2, 3, 97
    pts97 = enumerate_curve_points(a97, b97, p97)
    aff97 = [pt for pt in pts97 if pt is not None]
    ord97 = len(pts97)

    g_pt = (3, 6)
    n_sub = 5
    ord_g = point_order(g_pt, a97, p97, b=b97)
    g2 = scalar_mult(2, g_pt, a97, p97, b=b97)
    g3 = scalar_mult(3, g_pt, a97, p97, b=b97)
    g4 = scalar_mult(4, g_pt, a97, p97, b=b97)
    g5 = scalar_mult(5, g_pt, a97, p97, b=b97)
    if g5 is not None:
        raise ValueError(f"Se esperaba 5G = O, obtenido {g5}")

    # Ejemplo ECDSA de diapositivas: d=3, z=4, k=4
    d, z, k = 3, 4, 4
    q_pt = scalar_mult(d, g_pt, a97, p97, b=b97)
    assert q_pt is not None
    r_sig, s_sig = edu_ecdsa_sign(z, d, g_pt, a97, b97, p97, n_sub, k)
    ecdsa_ok = edu_ecdsa_verify(z, (r_sig, s_sig), q_pt, g_pt, a97, b97, p97, n_sub)

    r_point = scalar_mult(k, g_pt, a97, p97, b=b97)
    k_inv = pow(k, -1, n_sub)
    w = pow(s_sig, -1, n_sub)
    u1 = (z * w) % n_sub
    u2 = (r_sig * w) % n_sub
    u1_g = scalar_mult(u1, g_pt, a97, p97, b=b97)
    u2_q = scalar_mult(u2, q_pt, a97, p97, b=b97)
    p_ver = point_add(u1_g, u2_q, a97, p97, b=b97)

    # Demostración en vivo de reutilización de nonce k=4 con z'=2
    z_alt = 2
    r_alt, s_alt = edu_ecdsa_sign(z_alt, d, g_pt, a97, b97, p97, n_sub, k)
    k_rec = ((z - z_alt) * pow((s_sig - s_alt) % n_sub, -1, n_sub)) % n_sub
    d_rec = (pow(r_sig, -1, n_sub) * (s_sig * k_rec - z)) % n_sub

    fig = plt.figure(figsize=(17.8, 8.8))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.06, 1.22], wspace=0.22)

    # ------------------------------------------------------------------
    # Panel 1: E(F_17)
    # ------------------------------------------------------------------
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_title(
        "1. Puntos de E(F₁₇): y² ≡ x³ + 2x + 2",
        fontsize=12.0,
        fontweight="bold",
        pad=10,
    )

    special17 = {p_base17, neg_p17, two_p17}
    rest17 = [pt for pt in aff17 if pt not in special17]
    ax1.scatter(
        [pt[0] for pt in rest17],
        [pt[1] for pt in rest17],
        s=75,
        color="#bfdbfe",
        edgecolors="#1d4ed8",
        linewidths=1.1,
        zorder=2,
        label="Puntos afines",
    )
    ax1.axhline(p17 / 2, color="#94a3b8", linestyle=":", linewidth=1.1, zorder=1)
    ax1.plot(
        [p_base17[0], neg_p17[0]],
        [p_base17[1], neg_p17[1]],
        color="#dc2626",
        linestyle="--",
        linewidth=1.2,
        alpha=0.75,
        zorder=2,
    )

    ax1.scatter([p_base17[0]], [p_base17[1]], s=170, color="#16a34a", edgecolors="#052e16", linewidths=1.5, marker="D", zorder=4, label="P=(5,1)")
    ax1.scatter([neg_p17[0]], [neg_p17[1]], s=140, color="#dc2626", edgecolors="#450a0a", linewidths=1.4, zorder=4, label="-P=(5,16)")
    if two_p17 is not None:
        ax1.scatter([two_p17[0]], [two_p17[1]], s=140, color="#f59e0b", edgecolors="#78350f", linewidths=1.4, zorder=4, label="2P=(6,3)")

    ax1.annotate(
        f"P = {_fmt_point(p_base17)}",
        xy=p_base17,
        xytext=(2.3, -0.65),
        fontsize=8.6,
        fontweight="bold",
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.20", facecolor="#dcfce7", edgecolor="#16a34a", lw=1.0),
        arrowprops=dict(arrowstyle="-", color="#16a34a", lw=1.0),
        zorder=5,
    )
    ax1.annotate(
        f"-P = {_fmt_point(neg_p17)}",
        xy=neg_p17,
        xytext=(5.0, 17.55),
        fontsize=8.6,
        fontweight="bold",
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.20", facecolor="#fee2e2", edgecolor="#dc2626", lw=1.0),
        arrowprops=dict(arrowstyle="-", color="#dc2626", lw=1.0),
        zorder=5,
    )
    if two_p17 is not None:
        ax1.annotate(
            f"2P = {_fmt_point(two_p17)}",
            xy=two_p17,
            xytext=(10.2, 3.3),
            fontsize=8.6,
            fontweight="bold",
            ha="center",
            va="center",
            bbox=dict(boxstyle="round,pad=0.20", facecolor="#fef3c7", edgecolor="#d97706", lw=1.0),
            arrowprops=dict(arrowstyle="-", color="#d97706", lw=1.0),
            zorder=5,
        )

    ax1.set_xlim(-1.4, 17.6)
    ax1.set_ylim(-1.8, 18.6)
    ax1.set_xticks(range(0, p17, 2))
    ax1.set_yticks(range(0, p17, 2))
    ax1.set_xlabel("x ∈ F₁₇", fontsize=10.0, fontweight="bold")
    ax1.set_ylabel("y ∈ F₁₇", fontsize=10.0, fontweight="bold")
    ax1.grid(True, linestyle="--", alpha=0.35, zorder=0)
    ax1.text(
        0.5,
        -0.165,
        f"#E(F₁₇) = {ord17} (18 afines + O)  |  ord(P) = {ord_p17}",
        transform=ax1.transAxes,
        ha="center",
        va="top",
        fontsize=9.1,
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#eef4fb", edgecolor="#5b8cc7", lw=1.1),
    )

    # ------------------------------------------------------------------
    # Panel 2: E(F_97) y subgrupo de G=(3,6)
    # ------------------------------------------------------------------
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_title(
        "2. E(F₉₇): y² ≡ x³ + 2x + 3 y subgrupo ⟨G⟩",
        fontsize=12.0,
        fontweight="bold",
        pad=10,
    )

    subgroup = {g_pt, g2, g3, g4}
    rest97 = [pt for pt in aff97 if pt not in subgroup]
    ax2.scatter(
        [pt[0] for pt in rest97],
        [pt[1] for pt in rest97],
        s=30,
        color="#bfdbfe",
        edgecolors="#1d4ed8",
        linewidths=0.65,
        alpha=0.82,
        zorder=2,
    )
    ax2.axhline(p97 / 2, color="#94a3b8", linestyle=":", linewidth=1.1, zorder=1)
    ax2.text(32, p97 / 2 + 2.2, "simetría y ↔ 97 - y", fontsize=8.0, color="#64748b", style="italic")

    # Conectores del subgrupo cíclico G -> 2G -> 3G -> 4G
    for p_start, p_end, rad in ((g_pt, g2, 0.14), (g2, g3, 0.0), (g3, g4, 0.14)):
        if p_start is None or p_end is None:
            continue
        ax2.add_patch(
            FancyArrowPatch(
                p_start,
                p_end,
                connectionstyle=f"arc3,rad={rad}",
                arrowstyle="-|>,head_length=5.5,head_width=3.2",
                color="#d97706",
                linewidth=1.6,
                linestyle="--",
                shrinkA=6,
                shrinkB=7,
                zorder=3,
            )
        )
    # Línea de simetría 4G <-> G
    if g4 is not None:
        ax2.plot([g_pt[0], g4[0]], [g_pt[1], g4[1]], color="#94a3b8", linestyle=":", linewidth=1.1, zorder=2)

    sub_styles = [
        (g_pt, "G=(3,6)", (26, 12), "#16a34a", "#052e16", "#dcfce7", "D", 145),
        (g2, "2G=(80,10)", (54, 14), "#f59e0b", "#78350f", "#fef3c7", "o", 130),
        (g3, "3G=Q=(80,87)", (52, 83), "#7c3aed", "#3b0764", "#f3e8ff", "s", 135),
        (g4, "4G=(3,91)", (27, 86), "#dc2626", "#450a0a", "#fee2e2", "o", 130),
    ]
    for pt, lbl, txt_xy, fc, ec, bg, marker, sz in sub_styles:
        if pt is None:
            continue
        ax2.scatter([pt[0]], [pt[1]], s=sz, color=fc, edgecolors=ec, linewidths=1.5, marker=marker, zorder=4)
        ax2.annotate(
            lbl,
            xy=pt,
            xytext=txt_xy,
            ha="center",
            va="center",
            fontsize=8.3,
            fontweight="bold",
            color="#0f172a",
            bbox=dict(boxstyle="round,pad=0.22", facecolor=bg, edgecolor=ec, lw=1.0),
            arrowprops=dict(arrowstyle="-", color=ec, lw=1.0, shrinkA=2, shrinkB=5),
            zorder=5,
        )

    ax2.set_xlim(-6, 102)
    ax2.set_ylim(-6, 102)
    ax2.set_xticks([0, 20, 40, 60, 80, 96])
    ax2.set_yticks([0, 20, 40, 60, 80, 96])
    ax2.set_xlabel("x ∈ F₉₇", fontsize=10.0, fontweight="bold")
    ax2.set_ylabel("y ∈ F₉₇", fontsize=10.0, fontweight="bold")
    ax2.grid(True, linestyle="--", alpha=0.35, zorder=0)
    ax2.text(
        0.5,
        -0.165,
        f"#E(F₉₇) = {ord97} (99 afines + O)  |  ord(G) = {ord_g}  |  5G = O",
        transform=ax2.transAxes,
        ha="center",
        va="top",
        fontsize=9.1,
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#fff7ed", edgecolor="#d97706", lw=1.1),
    )

    # ------------------------------------------------------------------
    # Panel 3: Tarjetas ejecutadas de ECDSA y riesgo de reutilizar k
    # ------------------------------------------------------------------
    ax3 = fig.add_subplot(gs[0, 2])
    ax3.set_xlim(0, 10)
    ax3.set_ylim(0, 10)
    ax3.axis("off")
    ax3.set_title(
        "3. Ejemplo ECDSA ejecutado y riesgo del nonce k",
        fontsize=12.0,
        fontweight="bold",
        pad=10,
    )

    # Card 1: Dominio y clave pública
    _draw_card(ax3, 0.12, 7.92, 9.76, 1.92, facecolor="#eef4fb", edgecolor="#3b82f6")
    ax3.text(
        0.34,
        9.46,
        "A. Parámetros y clave pública Q = dG",
        fontsize=10.0,
        fontweight="bold",
        color="#1e3a8a",
        va="center",
    )
    ax3.text(
        0.34,
        8.96,
        f"E(F₉₇): y² ≡ x³ + {a97}x + {b97} (mód {p97}),  G = {_fmt_point(g_pt)},  n = {n_sub}",
        fontsize=9.2,
        color="#1e293b",
        va="center",
    )
    ax3.text(
        0.34,
        8.36,
        f"Clave privada d = {d}  →  Q = {d}G = {_fmt_point(q_pt)}",
        fontsize=9.5,
        fontweight="bold",
        color="#0f172a",
        va="center",
    )

    # Card 2: Firma edu_ecdsa_sign
    _draw_card(ax3, 0.12, 5.42, 9.76, 2.22, facecolor="#fff7ed", edgecolor="#d97706")
    ax3.text(
        0.34,
        7.30,
        f"B. Firma edu_ecdsa_sign(z={z}, d={d}, k={k})",
        fontsize=10.0,
        fontweight="bold",
        color="#92400e",
        va="center",
    )
    ax3.text(
        0.34,
        6.78,
        f"R = kG = {k}G = {_fmt_point(r_point)}   ⇒   r = x(R) mód {n_sub} = {r_sig}",
        fontsize=9.2,
        color="#1e293b",
        va="center",
    )
    ax3.text(
        0.34,
        6.26,
        f"k⁻¹ mód {n_sub} = {k_inv},   s = k⁻¹(z + r·d) mód {n_sub} = {k_inv}·({z} + {r_sig}·{d}) mód {n_sub} = {s_sig}",
        fontsize=9.2,
        color="#1e293b",
        va="center",
    )
    ax3.text(
        0.34,
        5.74,
        f"Firma emitida: (r, s) = ({r_sig}, {s_sig})",
        fontsize=9.5,
        fontweight="bold",
        color="#78350f",
        va="center",
    )

    # Card 3: Verificación edu_ecdsa_verify
    _draw_card(ax3, 0.12, 2.74, 9.76, 2.40, facecolor="#ecfdf5", edgecolor="#16a34a")
    ax3.text(
        0.34,
        4.80,
        f"C. Verificación edu_ecdsa_verify(z={z}, sig=({r_sig}, {s_sig}))",
        fontsize=10.0,
        fontweight="bold",
        color="#14532d",
        va="center",
    )
    ax3.text(
        0.34,
        4.26,
        f"w = s⁻¹ mód {n_sub} = {w}   |   u₁ = z·w mód {n_sub} = {u1}   |   u₂ = r·w mód {n_sub} = {u2}",
        fontsize=9.2,
        color="#1e293b",
        va="center",
    )
    ax3.text(
        0.34,
        3.72,
        f"u₁G = {u1}G = {_fmt_point(u1_g)},   u₂Q = {u2}Q = {_fmt_point(u2_q)}",
        fontsize=9.2,
        color="#1e293b",
        va="center",
    )
    ax3.text(
        0.34,
        3.14,
        f"u₁G + u₂Q = {_fmt_point(p_ver)}  ⇒  x(P_ver) mód {n_sub} = {p_ver[0] % n_sub if p_ver else '?'} = r  [Válida: {ecdsa_ok}]",
        fontsize=8.75,
        fontweight="bold",
        color="#052e16",
        va="center",
    )

    # Card 4: Advertencia reutilización de nonce k
    _draw_card(ax3, 0.12, 0.14, 9.76, 2.32, facecolor="#fef2f2", edgecolor="#dc2626", linewidth=1.6)
    ax3.text(
        0.34,
        2.12,
        "ALERTA DE SEGURIDAD: Reutilizar el nonce k revela d",
        fontsize=10.0,
        fontweight="bold",
        color="#991b1b",
        va="center",
    )
    ax3.text(
        0.34,
        1.58,
        f"Mismo k={k} con z={z} → ({r_sig}, {s_sig}) y z'={z_alt} → ({r_alt}, {s_alt}) (mismo r={r_sig}):",
        fontsize=9.1,
        color="#1e293b",
        va="center",
    )
    ax3.text(
        0.34,
        1.04,
        f"k = (z - z')(s - s')⁻¹ mód {n_sub} = ({z} - {z_alt})({s_sig} - {s_alt})⁻¹ mód {n_sub} = {k_rec}",
        fontsize=9.1,
        color="#1e293b",
        va="center",
    )
    ax3.text(
        0.34,
        0.48,
        f"d = r⁻¹(s·k - z) mód {n_sub} = {d_rec}  (¡clave privada comprometida!)",
        fontsize=9.4,
        fontweight="bold",
        color="#991b1b",
        va="center",
    )

    fig.suptitle(
        "Curvas elípticas educativas sobre F₁₇ y F₉₇ y ejemplo ECDSA verificado (Guía 10 — UNSAAC)",
        fontsize=14.4,
        fontweight="bold",
        y=0.98,
    )
    fig.savefig(output_path, **_SAVE_KWARGS)
    plt.close(fig)
    return output_path


def main() -> None:
    p1 = plot_13p_didactic()
    p2 = plot_ecdsa_curves_didactic()
    print(f"Visualizaciones guardadas: {p1.name}, {p2.name}")


if __name__ == "__main__":
    main()
