"""Style matplotlib dung chung cho moi hinh bao cao (EDA + ket qua mo hinh).

Theo skill dataviz (palette tham chieu, ban light vi hinh dung cho Word/slide):
  - mau categorical gan theo THU TU co dinh, khong xoay vong; scatter toi da 3 mau
  - sequential = mot hue (xanh) nhat -> dam; khong dung bang mau cau vong
  - net mong (bar <= ~24px, line 2px), grid hairline lien (khong net dut), truc mo
  - chu dung mau muc (ink), khong dung mau series; >= 2 series luon co legend
Bang mau da chay scripts/validate_palette.js (4 slot dau: PASS; aqua/vang < 3:1
voi nen -> luon kem legend/nhan truc tiep).
"""
from __future__ import annotations

import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.text import Text
from matplotlib.ticker import FixedFormatter, FixedLocator, FuncFormatter

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
AXIS = "#c3c2b7"
NEUTRAL = "#c3c2b7"  # "phan con lai" / binh thuong khi lam noi bat mot nhom

SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
BLUE_RAMP = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]
SEQ_BLUE = LinearSegmentedColormap.from_list("seq_blue", BLUE_RAMP)

# Thu tu co dinh cho cac thuc the lap lai giua nhieu hinh (mau di theo thuc the).
ATTACK_COLORS = dict(zip(["brute_force", "sqli", "scan", "ddos"], SERIES[:4]))


def apply() -> None:
    plt.rcParams.update(
        {
            "figure.facecolor": SURFACE,
            "axes.facecolor": SURFACE,
            "savefig.facecolor": SURFACE,
            "font.family": ["Segoe UI", "DejaVu Sans", "sans-serif"],
            "font.size": 10,
            "text.color": INK,
            "axes.labelcolor": INK_2,
            "axes.titlecolor": INK,
            "axes.titlesize": 12,
            "axes.titleweight": "semibold",
            "axes.titlelocation": "left",
            "axes.edgecolor": AXIS,
            "axes.linewidth": 0.8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "axes.axisbelow": True,
            "grid.color": GRID,
            "grid.linewidth": 0.8,
            "grid.linestyle": "-",
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "xtick.labelcolor": INK_2,
            "ytick.labelcolor": INK_2,
            "lines.linewidth": 2,
            "lines.solid_capstyle": "round",
            "lines.solid_joinstyle": "round",
            "legend.frameon": False,
            "legend.labelcolor": INK_2,
            "axes.prop_cycle": plt.cycler(color=SERIES),
        }
    )


def subtitle(ax, text: str) -> None:
    """Dong phu de mau muc phu ngay duoi tieu de."""
    ax.text(0, 1.01, text, transform=ax.transAxes, color=INK_2, fontsize=9, va="bottom")


def bar_kwargs(color: str) -> dict:
    """Bar mong + khe 2px mau nen giua cac bar canh nhau (thay cho vien)."""
    return {"color": color, "edgecolor": SURFACE, "linewidth": 2}


# Chu trong hinh nam trong file Word nen theo cung quy tac van phong voi bao cao: chi dau phay, dau cham.
FORBIDDEN = set("()\"'“”‘’;:?!-‐‑–—−→←")


def vn(value, decimals: int = 0) -> str:
    """So kieu Viet Nam: dau cham phan nghin, dau phay thap phan (1.891.709, 0,72)."""
    return _swap(f"{value:,.{decimals}f}")


def pct(ratio: float, decimals: int = 1) -> str:
    """Ty le 0..1 thanh chuoi phan tram kieu Viet Nam, vi du 0,58 %."""
    return f"{vn(ratio * 100, decimals)} %"


def vn_formatter(decimals: int = 0, suffix: str = "") -> FuncFormatter:
    return FuncFormatter(lambda v, _: vn(v, decimals) + suffix)


_SWAP = str.maketrans({".": ",", ",": "."})


def _swap(text: str) -> str:
    return text.translate(_SWAP)


def finalize(fig) -> int:
    """Dua nhan truc ve kieu Viet Nam roi kiem tra moi chu trong hinh.

    Truc ngay dung dd/mm thay cho yyyy-mm-dd (co gach). Truc log dung so thuong thay cho 10^-1 (co dau tru).
    Truc so con lai chot nhan da ve va doi dau thap phan; nhan chu nhu ten host, path giu nguyen vi la du lieu.
    Tra ve so chuoi con ky tu cam, in canh bao tung chuoi.
    """
    fig.canvas.draw()
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            fmt = axis.get_major_formatter()
            if isinstance(fmt, (mdates.AutoDateFormatter, mdates.ConciseDateFormatter, mdates.DateFormatter)):
                axis.set_major_formatter(mdates.DateFormatter("%d/%m"))
            elif axis.get_scale() == "log" and not isinstance(fmt, (FuncFormatter, FixedFormatter)):
                axis.set_major_formatter(FuncFormatter(lambda v, _: _swap(f"{v:,.10g}")))
            elif not isinstance(fmt, (FuncFormatter, FixedFormatter)):
                labels = [t.get_text() for t in axis.get_majorticklabels()]
                if all(_NUMERIC.fullmatch(t) for t in labels if t):
                    axis.set_major_locator(FixedLocator(list(axis.get_majorticklocs())))
                    axis.set_major_formatter(FixedFormatter([_swap(t) for t in labels]))
    fig.canvas.draw()
    bad = sorted({t.get_text() for t in _drawn_texts(fig) if any(c in FORBIDDEN for c in t.get_text())})
    for text in bad:
        print(f"  CANH BAO chu co ky tu cam: {text!r}")
    return len(bad)


# Nhan so do matplotlib ve: chu so, dau cham, phay, dau tru unicode, phan tram.
_NUMERIC = re.compile(r"[\d.,−%\s]+")
# Dinh danh du lieu (host, path, IP) khong co khoang trang ma co dau cham hoac gach cheo: khong sua duoc.
_IDENTIFIER = re.compile(r"\S*[./]\S*")


def _drawn_texts(fig) -> list:
    """Chu that su hien tren hinh: bo tick nam ngoai vung truc va nhan la dinh danh du lieu."""
    ticks, keep = set(), []
    for ax in fig.axes:
        for axis, (lo, hi) in ((ax.xaxis, ax.get_xlim()), (ax.yaxis, ax.get_ylim())):
            lo, hi = min(lo, hi), max(lo, hi)
            for tick in axis.get_major_ticks() + axis.get_minor_ticks():
                for label in (tick.label1, tick.label2):
                    ticks.add(id(label))
                    if label.get_visible() and lo <= tick.get_loc() <= hi and not _IDENTIFIER.fullmatch(label.get_text()):
                        keep.append(label)
    keep += [t for t in fig.findobj(Text) if id(t) not in ticks and t.get_visible()]
    return keep


def save(fig, out_dir, name: str) -> None:
    fig.tight_layout()
    finalize(fig)
    # Nhan truc doi sau khi dan trang (vi du 1.000.000 dai hon 10^6) nen dan lai mot lan.
    fig.tight_layout()
    path = out_dir / name
    fig.savefig(path, dpi=160)
    plt.close(fig)
    print(f"  {path}")
