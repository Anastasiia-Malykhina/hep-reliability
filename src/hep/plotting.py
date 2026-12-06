"""Plotting helpers. Figures are written to reports/figures/."""
from __future__ import annotations

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

REAL = "#1f5fa8"       # heartbeat-locked signal
SURROGATE = "#9a9a9a"  # surrogate (random-time) control
MARK = "#d95f02"       # detected R-peaks / second trace
BASE, SMALL, TICK = 8, 7, 6


def set_style() -> None:
    mpl.rcParams.update({
        "font.size": BASE, "axes.titlesize": BASE, "axes.labelsize": BASE,
        "legend.fontsize": SMALL, "xtick.labelsize": TICK, "ytick.labelsize": TICK,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.titlelocation": "left", "axes.linewidth": 0.6,
        "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "legend.frameon": False, "savefig.dpi": 300, "figure.dpi": 120,
        "font.family": "sans-serif",
    })


def plot_ecg_traces(records: list[dict], path) -> plt.Figure:
    """One 10 s ECG excerpt per recording with the detected R-peaks marked."""
    set_style()
    fig, axes = plt.subplots(len(records), 1, figsize=(7.2, 0.72 * len(records) + 0.9), sharex=True)
    for ax, rec in zip(axes, records):
        t, x = rec["t"], rec["ecg"]
        z = (x - x.mean()) / x.std()
        ax.plot(t, z, color="0.2", lw=0.6)
        ax.plot(rec["peak_t"], np.interp(rec["peak_t"], t, z), ls="none", marker="o", ms=3.2,
                mfc="none", mec=MARK, mew=0.9, label="peak marked by NeuroKit2")
        top = z.max() + 0.12 * np.ptp(z)
        ax.plot(rec["qrs_t"], np.full(len(rec["qrs_t"]), top), ls="none", marker="v", ms=3.0,
                mfc=REAL, mec="none", label="QRS complex (steepest slope)")
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.set_ylabel(rec["label"], rotation=0, ha="right", va="center", fontsize=SMALL)
        ax.margins(x=0.01, y=0.12)
    axes[0].legend(loc="lower right", bbox_to_anchor=(1.0, 1.0), borderaxespad=0.1, handletextpad=0.3, ncol=2,
                   columnspacing=1.2)
    axes[-1].set_xlabel("Time in excerpt (s)")
    fig.suptitle("ECG as recorded (10 s per recording, z-scored for display)", x=0.01, ha="left", fontsize=BASE)
    fig.subplots_adjust(left=0.17, right=0.985, top=0.9, bottom=0.09, hspace=0.25)
    fig.savefig(path)
    return fig


def plot_cfa(records_a: list[dict], records_b: list[dict], path) -> plt.Figure:
    """R-peak-locked average of uncleaned EEG, all channels, against random-time surrogates."""
    set_style()
    ncol = max(len(records_a), len(records_b))
    fig = plt.figure(figsize=(7.2, 4.3))
    gs = fig.add_gridspec(2, ncol, left=0.075, right=0.99, top=0.86, bottom=0.12, hspace=0.62, wspace=0.08)
    rows = [(records_a, "Dataset A (rest, eyes closed): EEG as recorded (no filter, reference FCz)"),
            (records_b, "Dataset B (rest, eyes open): EEG_Filtered_Data as shared, locked to the QRS complex")]
    for r, (records, header) in enumerate(rows):
        first = None
        for c, rec in enumerate(records):
            ax = fig.add_subplot(gs[r, c], sharey=first)
            first = first or ax
            t = rec["times"] * 1000
            ax.fill_between(t, rec["sur_lo"], rec["sur_hi"], color=SURROGATE, alpha=0.55, lw=0)
            ax.plot(t, rec["avg"].T, color=REAL, lw=0.35, alpha=0.55)
            ax.axvline(0, color="0.3", lw=0.5, ls=":")
            ax.set_title(rec["label"], fontsize=SMALL, pad=2)
            ax.set_xticks([-200, 0, 200, 400])
            ax.margins(x=0)
            if c == 0:
                ax.set_ylabel("EEG (\u00b5V)")
            else:
                ax.tick_params(labelleft=False)
        fig.text(0.075, first.get_position().y1 + 0.055, header, ha="left", va="bottom", fontsize=BASE)
    handles = [mpl.lines.Line2D([], [], color=REAL, lw=1.0, label="average locked to heartbeats,\none line per EEG channel"),
               mpl.patches.Patch(color=SURROGATE, alpha=0.55, label="same number of events at random times\n(central 95% over channels and 200 draws)")]
    pos = fig.add_subplot(gs[1, len(records_b):]).get_position() if len(records_b) < ncol else None
    if pos is not None:
        fig.axes[-1].axis("off")
        fig.legend(handles=handles, loc="center left", bbox_to_anchor=(pos.x0 + 0.01, (pos.y0 + pos.y1) / 2),
                   handlelength=1.4, labelspacing=1.0)
    fig.supxlabel("Time from heartbeat (ms): detected R-peak in A, QRS complex in B", fontsize=BASE, y=0.02)
    fig.savefig(path)
    return fig


def plot_alignment(records: list[dict], path) -> plt.Figure:
    """Dataset B: separate raw ECG file against the EKG channel stored inside the EEG file."""
    set_style()
    fig, axes = plt.subplots(2, len(records), figsize=(7.2, 3.7), sharey="row")
    for c, rec in enumerate(records):
        top, bot = axes[0, c], axes[1, c]
        top.plot(rec["t"], rec["raw_file"], color=MARK, lw=2.6, alpha=0.55, label="separate raw ECG file")
        top.plot(rec["t"], rec["embedded"], color="0.1", lw=0.6, label="EKG channel inside the EEG file")
        top.set_title(rec["label"], fontsize=SMALL, pad=2)
        top.set_xlabel("Time in recording (s)")
        top.set_xticks(np.arange(rec["t"][0], rec["t"][-1] + 0.01, 0.5))
        top.margins(x=0)
        bot.plot(rec["lags_ms"], rec["xcorr"], color=REAL, lw=0.8)
        bot.axvline(rec["lag_ms"], color="0.3", lw=0.5, ls=":")
        bot.set_xlabel("Lag (ms)")
        bot.set_xticks([-500, 0, 500])
        bot.margins(x=0)
        bot.annotate(f"peak at {rec['lag_ms']:.0f} ms", xy=(rec["lag_ms"], rec["xcorr"].max()),
                     xytext=(8, -2), textcoords="offset points", fontsize=SMALL, va="top")
    axes[0, 0].set_ylabel("ECG (\u00b5V)")
    axes[1, 0].set_ylabel("Cross-correlation of\nraw file with EEG file")
    axes[0, -1].legend(loc="lower right", bbox_to_anchor=(1.0, 1.12), ncol=2, borderaxespad=0, columnspacing=1.2)
    fig.subplots_adjust(left=0.085, right=0.985, top=0.86, bottom=0.12, hspace=0.6, wspace=0.08)
    fig.savefig(path)
    return fig


def plot_overview(rec: dict, path) -> plt.Figure:
    """Explanatory figure: a few seconds of ECG and EEG, with the EEG window that follows each heartbeat."""
    set_style()
    fig, (a_ecg, a_eeg) = plt.subplots(2, 1, figsize=(7.2, 3.3), sharex=True, height_ratios=[1, 1.25])
    a_ecg.plot(rec["t"], rec["ecg"], color="0.2", lw=0.7)
    a_ecg.plot(rec["peak_t"], np.interp(rec["peak_t"], rec["t"], rec["ecg"]), ls="none", marker="o", ms=4,
               mfc="none", mec=MARK, mew=1.0, label="R-peak: the sharp electrical spike of each heartbeat")
    a_ecg.set_ylabel("Heart (ECG)")
    a_ecg.set_yticks([])
    a_ecg.legend(loc="lower right", bbox_to_anchor=(1.0, 1.0), borderaxespad=0.1, handletextpad=0.3)
    a_eeg.plot(rec["t"], rec["eeg"], color=REAL, lw=0.6)
    for k, pt in enumerate(rec["peak_t"]):
        a_eeg.axvspan(pt, min(pt + rec["window_s"], rec["t"][-1]), color=REAL, alpha=0.13, lw=0,
                      label=f"the {rec['window_s'] * 1000:.0f} ms of EEG after each heartbeat" if k == 0 else None)
        for ax in (a_ecg, a_eeg):
            ax.axvline(pt, color="0.35", lw=0.5, ls=":")
    a_eeg.set_ylabel(f"Brain (EEG at {rec['channel']}, \u00b5V)")
    a_eeg.set_xlabel("Time (s)")
    a_eeg.legend(loc="upper right", bbox_to_anchor=(1.0, -0.2), borderaxespad=0.1, handletextpad=0.4)
    a_eeg.margins(x=0)
    fig.suptitle("The heartbeat-evoked potential is the average of the EEG windows that follow each heartbeat",
                 x=0.01, ha="left", fontsize=BASE)
    fig.subplots_adjust(left=0.085, right=0.985, top=0.83, bottom=0.2, hspace=0.12)
    fig.savefig(path)
    return fig


def plot_detector_qc(examples: list[dict], table, limits: dict, path) -> plt.Figure:
    """Where the library detector put its marks (two example sessions), and both checks across all sessions."""
    set_style()
    fig = plt.figure(figsize=(7.2, 6.0))
    outer = fig.add_gridspec(2, 1, height_ratios=[1.15, 1.0], hspace=0.42, left=0.09, right=0.985, top=0.93, bottom=0.075)
    top = outer[0].subgridspec(2, len(examples), height_ratios=[1.4, 1.0], hspace=0.12, wspace=0.22)
    bot = outer[1].subgridspec(2, 1, hspace=0.2)
    for j, ex in enumerate(examples):
        a_wave = fig.add_subplot(top[0, j])
        a_hist = fig.add_subplot(top[1, j], sharex=a_wave)
        a_wave.plot(ex["t_ms"], ex["ecg_avg"], color="0.2", lw=0.9)
        a_wave.axvline(0, color="0.35", lw=0.5, ls=":")
        a_wave.set_title(f"Session {ex['session']:02d}: {100 * ex['at_qrs_frac']:.0f}% of marks at the QRS complex")
        a_wave.tick_params(labelbottom=False)
        a_hist.hist(ex["mark_ms"], bins=np.arange(ex["t_ms"][0], ex["t_ms"][-1] + 10, 10), color=MARK, lw=0)
        a_hist.axvline(0, color="0.35", lw=0.5, ls=":")
        a_hist.set_xlabel("Time relative to the QRS complex (ms)")
        a_hist.margins(x=0)
        if j == 0:
            a_wave.set_ylabel("Average ECG (\u00b5V)")
            a_hist.set_ylabel("Detector marks\n(beats)")
    sess = table["session"].to_numpy()
    at_qrs = 100 * table["peaks_at_qrs_frac"].to_numpy()
    bad = 100 * table["bad_ibi_frac"].to_numpy()
    ok = at_qrs > 100 * limits["at_qrs_min"]
    a_pos = fig.add_subplot(bot[0])
    a_ibi = fig.add_subplot(bot[1], sharex=a_pos)
    a_pos.axhline(100 * limits["at_qrs_min"], color="0.5", lw=0.6, ls="--")
    a_pos.plot(sess[ok], at_qrs[ok], ls="none", marker="o", ms=3.2, color=REAL, label="passes")
    a_pos.plot(sess[~ok], at_qrs[~ok], ls="none", marker="o", ms=3.2, color=MARK, label="fails")
    a_pos.set_ylabel("Marks at the\nQRS complex (%)")
    a_pos.set_ylim(-6, 106)
    a_pos.tick_params(labelbottom=False)
    a_pos.legend(loc="lower right", ncol=2, handletextpad=0.1, columnspacing=1.0, borderaxespad=0.6)
    a_pos.set_title(f"Position check: {int((~ok).sum())} of {len(sess)} sessions fail; "
                    f"interval check: {int((bad >= 100 * limits['bad_ibi_max']).sum())} of {len(sess)} fail")
    a_ibi.axhline(100 * limits["bad_ibi_max"], color="0.5", lw=0.6, ls="--")
    a_ibi.plot(sess[ok], bad[ok], ls="none", marker="o", ms=3.2, color=REAL)
    a_ibi.plot(sess[~ok], bad[~ok], ls="none", marker="o", ms=3.2, color=MARK)
    a_ibi.set_ylabel("Intervals outside\n400\u20131500 ms (%)")
    a_ibi.set_ylim(-0.4, 100 * limits["bad_ibi_max"] + 0.9)
    a_ibi.set_xlabel("Session")
    a_ibi.set_xlim(0, len(sess) + 1)
    a_ibi.text(len(sess) + 0.6, 100 * limits["bad_ibi_max"] + 0.15, "limit in the brief", ha="right", va="bottom",
               fontsize=TICK, color="0.35")
    a_pos.text(0.6, 100 * limits["at_qrs_min"] - 4, "required", ha="left", va="top", fontsize=TICK, color="0.35")
    fig.savefig(path)
    return fig
