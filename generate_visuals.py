"""
Generates publication-quality forensic diagrams and hex-viewer screenshots
from sample_disk.img for the comparative forensic report.
"""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from slack_lab import analyze_image

OUT_DIR = Path(__file__).parent / "figures"
OUT_DIR.mkdir(exist_ok=True)


def make_fig1_anatomy():
    fig, ax = plt.subplots(figsize=(9.5, 3.2), dpi=220)
    ax.set_xlim(0, 4096)
    ax.set_ylim(0, 3.1)
    ax.axis("off")

    # Title
    ax.text(0, 2.85, "Cluster #3 Physical Allocation vs. Logical File Size (REPORT.TXT, 4,096-byte Cluster)",
            fontsize=11, fontweight="bold", color="#0F172A")
    ax.text(0, 2.55, "8 Sectors x 512 Bytes/Sector = 4,096 Bytes  |  Logical EOF = 612 Bytes  |  Total Slack = 3,484 Bytes",
            fontsize=8.5, color="#475569")

    # Sector grid background (8 sectors)
    for s in range(8):
        x0 = s * 512
        rect = patches.Rectangle((x0, 1.05), 512, 1.1, linewidth=1.0, edgecolor="#94A3B8", facecolor="#F8FAFC")
        ax.add_patch(rect)
        ax.text(x0 + 256, 2.25, f"Sec {s}", ha="center", va="bottom", fontsize=7.5, color="#334155", fontweight="bold")

    # Active File Data: 0..612
    ax.add_patch(patches.Rectangle((0, 1.05), 612, 1.1, linewidth=1.2, edgecolor="#0369A1", facecolor="#BAE6FD"))
    ax.text(306, 1.60, "Active File Data\n612 B (14.9%)", ha="center", va="center", fontsize=8, fontweight="bold", color="#0C4A6E")

    # RAM Slack: 612..1024 (412 B)
    ax.add_patch(patches.Rectangle((612, 1.05), 412, 1.1, linewidth=1.2, edgecolor="#B45309", facecolor="#FDE68A"))
    ax.text(818, 1.60, "RAM\nSlack\n412 B", ha="center", va="center", fontsize=7.5, fontweight="bold", color="#78350F")

    # File Slack: 1024..4096 (3,072 B)
    ax.add_patch(patches.Rectangle((1024, 1.05), 3072, 1.1, linewidth=1.2, edgecolor="#B91C1C", facecolor="#FECACA"))
    ax.text(2560, 1.60, "File (Drive) Slack — 3,072 Bytes (6 Unallocated Sectors in Cluster)\nRetains residual data from deleted credentials_backup.txt (282 non-zero bytes recovered)",
            ha="center", va="center", fontsize=8.5, fontweight="bold", color="#7F1D1D")

    # EOF marker
    ax.plot([612, 612], [0.75, 2.25], color="#0F172A", linestyle="--", linewidth=1.3)
    ax.text(612, 0.65, "Logical EOF (Byte 612 / 0x0264)", ha="center", va="top", fontsize=7.5, fontweight="bold", color="#0F172A")

    # Sector boundary callout
    ax.plot([1024, 1024], [0.75, 2.25], color="#991B1B", linestyle=":", linewidth=1.1)
    ax.text(1024, 0.42, "Sector 1 End (Byte 1024)", ha="center", va="top", fontsize=7, color="#991B1B")

    # Cluster end
    ax.text(4096, 0.65, "Cluster EOF (Byte 4096)", ha="right", va="top", fontsize=7.5, color="#334155")

    plt.tight_layout(pad=0.3)
    fig.savefig(OUT_DIR / "fig1_slack_anatomy.png", dpi=220)
    plt.close(fig)


def make_fig2_hex_dump():
    img_data = (Path(__file__).parent / "sample_disk.img").read_bytes()
    c3_off = 0x007200  # Cluster 3 offset

    # Select representative slices from Cluster 3:
    # 1) End of active file + RAM slack boundary (0x007440 .. 0x0074DF) -> 10 lines
    # 2) Start of File Slack Sector 2 (0x007600 .. 0x0076DF) -> 14 lines
    slices = [
        ("ACTIVE DATA -> RAM SLACK BOUNDARY (Sector 1, Logical EOF at 0x007464)", 0x007440, 8),
        ("FILE SLACK RECOVERY (Sector 2, Offset 0x007600 — Residual Credentials)", 0x007600, 12),
    ]

    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=220)
    fig.patch.set_facecolor("#0F172A")
    ax.set_facecolor("#0F172A")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 26)
    ax.axis("off")

    # Window header bar
    ax.add_patch(patches.Rectangle((0, 24.4), 100, 1.6, facecolor="#1E293B", edgecolor="#334155"))
    ax.text(1.5, 25.2, "Forensic Hex Inspector — sample_disk.img | Volume: FORENSICLAB (FAT16) | Cluster #3 (LBA 57–64)",
            color="#E2E8F0", fontsize=8.2, fontweight="bold", va="center", family="monospace")

    # Legend pills
    ax.add_patch(patches.Rectangle((1.5, 23.2), 2.2, 0.8, facecolor="#38BDF8"))
    ax.text(4.3, 23.6, "Active File (REPORT.TXT)", color="#BAE6FD", fontsize=7.2, va="center", family="monospace")
    ax.add_patch(patches.Rectangle((27, 23.2), 2.2, 0.8, facecolor="#FBBF24"))
    ax.text(29.8, 23.6, "RAM Slack (Sector 1 tail)", color="#FDE68A", fontsize=7.2, va="center", family="monospace")
    ax.add_patch(patches.Rectangle((54, 23.2), 2.2, 0.8, facecolor="#F87171"))
    ax.text(56.8, 23.6, "File Slack (Residual Data)", color="#FECACA", fontsize=7.2, va="center", family="monospace")

    y = 22.0
    eof_addr = c3_off + 612      # 0x007464
    sec2_addr = c3_off + 1024    # 0x007600

    for title, start_addr, n_lines in slices:
        ax.text(1.5, y, f"▸ {title}", color="#94A3B8", fontsize=7.5, fontweight="bold", family="monospace", va="center")
        y -= 0.95
        ax.text(1.5, y, "Offset    00 01 02 03 04 05 06 07  08 09 0A 0B 0C 0D 0E 0F  |ASCII|",
                color="#64748B", fontsize=7.1, family="monospace", va="center")
        y -= 0.85

        for row in range(n_lines):
            addr = start_addr + row * 16
            chunk = img_data[addr:addr + 16]
            hex_left = " ".join(f"{b:02X}" for b in chunk[:8])
            hex_right = " ".join(f"{b:02X}" for b in chunk[8:])
            ascii_str = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)

            if addr + 15 < eof_addr:
                col = "#7DD3FC"  # active
            elif addr >= sec2_addr:
                col = "#FCA5A5"  # file slack
            elif addr < eof_addr <= addr + 15:
                col = "#FDE047"  # boundary line
            else:
                col = "#FCD34D"  # ram slack

            line = f"{addr:08X}  {hex_left}  {hex_right}  |{ascii_str}|"
            ax.text(1.5, y, line, color=col, fontsize=7.2, family="monospace", va="center")
            y -= 0.82
        y -= 0.45

    plt.tight_layout(pad=0.2)
    fig.savefig(OUT_DIR / "fig2_hex_dump_screenshot.png", dpi=220, facecolor="#0F172A")
    plt.close(fig)


def make_fig3_distribution():
    findings = analyze_image(Path(__file__).parent / "sample_disk.img")
    files = [f["filename"] for f in findings][::-1]
    logical = [f["logical_size"] for f in findings][::-1]
    ram_s = [f["ram_slack"] for f in findings][::-1]
    file_s = [f["file_slack"] for f in findings][::-1]
    nz = [f["non_zero_bytes"] for f in findings][::-1]

    fig, ax = plt.subplots(figsize=(9.0, 3.0), dpi=220)
    y = range(len(files))

    ax.barh(y, logical, color="#0284C7", label="Logical File Size (Active)")
    ax.barh(y, ram_s, left=logical, color="#F59E0B", label="RAM Slack (Last Sector Remainder)")
    left2 = [l + r for l, r in zip(logical, ram_s)]
    ax.barh(y, file_s, left=left2, color="#DC2626", alpha=0.85, label="File Slack (Unallocated Cluster Sectors)")

    for i, (f, l, r, fs, n) in enumerate(zip(files, logical, ram_s, file_s, nz)):
        tot_s = r + fs
        ax.text(4160, i, f"Total Slack: {tot_s:,} B | Non-Zero: {n} B", va="center", fontsize=8, color="#1E293B", fontweight="bold")

    ax.set_yticks(list(y))
    ax.set_yticklabels(files, fontsize=9, fontweight="bold", color="#0F172A")
    ax.set_xlim(0, 5850)
    ax.set_xlabel("Bytes per Allocated Cluster (4,096-Byte Cluster Size)", fontsize=8.5, color="#334155")
    ax.set_title("Slack Space Allocation & Residual Data Recovery Across Sample Volume (sample_disk.img)",
                 fontsize=10, fontweight="bold", color="#0F172A", pad=26)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=3, fontsize=7.6, frameon=True, facecolor="white", edgecolor="#CBD5E1")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    plt.tight_layout(pad=0.4)
    fig.savefig(OUT_DIR / "fig3_slack_distribution.png", dpi=220)
    plt.close(fig)


if __name__ == "__main__":
    make_fig1_anatomy()
    make_fig2_hex_dump()
    make_fig3_distribution()
    print("Generated all 3 figures in figures/")
