"""
Builds Unit4_Assignment2_Kartik.pdf (max 6 pages) using ReportLab.
Includes comparative study of FTK/FTK Imager, Autopsy, and The Sleuth Kit (TSK),
side-by-side comparison table, and hands-on slack space analysis of sample_disk.img.
"""

from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

BASE_DIR = Path(__file__).parent
OUT_PDF = BASE_DIR / "Unit4_Assignment2_Kartik.pdf"
FIG_DIR = BASE_DIR / "figures"

NAVY = colors.HexColor("#0F172A")
SLATE = colors.HexColor("#334155")
MUTED = colors.HexColor("#64748B")
ACCENT = colors.HexColor("#0284C7")
LIGHT_BG = colors.HexColor("#F1F5F9")
ALT_ROW = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")
WARN_BG = colors.HexColor("#FEF2F2")
WARN_BORDER = colors.HexColor("#DC2626")


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(0.65 * inch, 0.42 * inch, "Unit 4 Assignment 2 — Comparative Study of Forensic Tools & Slack Space Analysis")
    canvas.drawRightString(LETTER[0] - 0.65 * inch, 0.42 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf():
    doc = SimpleDocTemplate(
        str(OUT_PDF),
        pagesize=LETTER,
        leftMargin=0.62 * inch,
        rightMargin=0.62 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.62 * inch,
        title="Comparative Study of Forensic Tools and Slack Space Analysis",
        author="Kartik",
    )

    styles = getSampleStyleSheet()
    s_title = ParagraphStyle("TitleCustom", parent=styles["Title"], fontName="Helvetica-Bold",
                             fontSize=16.5, leading=20, textColor=NAVY, alignment=TA_LEFT, spaceAfter=4)
    s_sub = ParagraphStyle("SubCustom", parent=styles["Normal"], fontName="Helvetica",
                           fontSize=9.5, leading=13, textColor=SLATE, spaceAfter=8)
    s_h1 = ParagraphStyle("H1Custom", parent=styles["Heading1"], fontName="Helvetica-Bold",
                          fontSize=12, leading=15, textColor=NAVY, spaceBefore=9, spaceAfter=4)
    s_h2 = ParagraphStyle("H2Custom", parent=styles["Heading2"], fontName="Helvetica-Bold",
                          fontSize=10, leading=13, textColor=ACCENT, spaceBefore=6, spaceAfter=3)
    s_body = ParagraphStyle("BodyCustom", parent=styles["Normal"], fontName="Helvetica",
                            fontSize=8.9, leading=12.2, textColor=colors.HexColor("#1E293B"),
                            alignment=TA_JUSTIFY, spaceAfter=4)
    s_bullet = ParagraphStyle("BulletCustom", parent=s_body, leftIndent=12, bulletIndent=4, spaceAfter=2.5)
    s_cap = ParagraphStyle("CapCustom", parent=styles["Normal"], fontName="Helvetica-Oblique",
                           fontSize=8, leading=10.5, textColor=MUTED, alignment=TA_CENTER, spaceBefore=2, spaceAfter=6)
    s_tbl_hdr = ParagraphStyle("TblHdr", parent=styles["Normal"], fontName="Helvetica-Bold",
                               fontSize=8.1, leading=10, textColor=colors.white)
    s_tbl_cell = ParagraphStyle("TblCell", parent=styles["Normal"], fontName="Helvetica",
                                fontSize=7.8, leading=10.2, textColor=colors.HexColor("#1E293B"))
    s_tbl_bold = ParagraphStyle("TblBold", parent=s_tbl_cell, fontName="Helvetica-Bold", textColor=NAVY)

    story = []

    # --- Header Banner ---
    header_tbl = Table(
        [[
            Paragraph("<b>UNIT 4 — ASSIGNMENT 2</b><br/>"
                      "<font size='14'>Comparative Study of Forensic Tools and Slack Space Analysis</font><br/>"
                      "<font size='8.5' color='#475569'>Author: Kartik  |  Date: December 1, 2026  |  "
                      "Focus: FTK / FTK Imager, Autopsy, &amp; The Sleuth Kit (TSK)</font>",
                      ParagraphStyle("Banner", fontName="Helvetica", fontSize=9, leading=14, textColor=NAVY))
        ]],
        colWidths=[7.26 * inch],
    )
    header_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("LINEBELOW", (0, 0), (-1, -1), 2, ACCENT),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(header_tbl)
    story.append(Spacer(1, 6))

    # --- Section 1 ---
    story.append(Paragraph("1. Introduction &amp; Forensic Relevance of Slack Space", s_h1))
    story.append(Paragraph(
        "File systems allocate storage in fixed-size logical blocks called <b>clusters</b> (typically 4,096 bytes on modern NTFS, "
        "FAT32, and ext4 volumes), each composed of multiple 512-byte hardware <b>sectors</b>. Because a file's logical size rarely "
        "aligns to an exact cluster boundary, the unused portion between the logical End-of-File (EOF) and the physical end of the "
        "allocated cluster forms <b>slack space</b>. Because operating systems do not zero-fill newly allocated clusters for performance "
        "reasons, slack space frequently preserves high-value forensic artifacts from previously deleted or overwritten files.",
        s_body
    ))
    story.append(Paragraph(
        "• <b>RAM Slack:</b> The residual bytes from the logical EOF to the end of the last occupied 512-byte sector. Legacy OSes "
        "(MS-DOS/Windows 9x) padded this region with uninitialized kernel/RAM buffer contents; modern Windows (NTFS) and Linux kernels "
        "zero-pad the remainder of the last sector, though legacy FAT media and custom I/O buffers can still leak memory fragments.",
        s_bullet
    ))
    story.append(Paragraph(
        "• <b>File (Drive) Slack:</b> All remaining unallocated sectors from the end of the last occupied sector to the end of the "
        "cluster. This region retains whatever data previously resided on those disk sectors until overwritten by a larger file.",
        s_bullet
    ))
    story.append(Paragraph(
        "• <b>NTFS Resident &amp; Volume Slack:</b> On NTFS, files smaller than ~700 bytes are stored directly inside the 1,024-byte "
        "Master File Table (MFT) record, creating MFT record slack. Unpartitioned or post-volume sectors form volume/partition slack.",
        s_bullet
    ))

    fig1 = Image(str(FIG_DIR / "fig1_slack_anatomy.png"), width=7.15 * inch, height=2.40 * inch)
    story.append(fig1)
    story.append(Paragraph("Figure 1: Physical cluster anatomy of Cluster #3 (4,096 B) showing Active Data, RAM Slack, and File Slack.", s_cap))

    # --- Section 2 ---
    story.append(Paragraph("2. Comparative Study of Forensic Tools", s_h1))
    story.append(Paragraph(
        "Three widely adopted digital forensics tools—<b>AccessData FTK / FTK Imager</b>, <b>Autopsy</b>, and "
        "<b>The Sleuth Kit (TSK)</b>—were evaluated for their slack space extraction, visualization, automation, and reporting capabilities.",
        s_body
    ))

    story.append(Paragraph("2.1 AccessData FTK &amp; FTK Imager", s_h2))
    story.append(Paragraph(
        "<b>FTK Imager</b> (freeware) and <b>Forensic Toolkit (FTK)</b> (commercial enterprise suite) provide deep, sector-accurate "
        "visibility into slack space. FTK Imager features a classic three-pane GUI (Evidence Tree, File List, and Hex/Text/Properties Viewer) "
        "that displays exact logical vs. physical byte counts and allows examiners to inspect or export slack space directly. Full FTK "
        "extends this with automated <b>dtSearch</b> full-text indexing of file slack and unallocated clusters, KFF hash filtering, and "
        "automated HTML/PDF/XML case reporting with bookmarked slack hits. Its primary limitation is licensing cost for full FTK and "
        "minimal scripting flexibility in FTK Imager's standalone CLI (which focuses on imaging rather than granular slack extraction).",
        s_body
    ))

    story.append(Paragraph("2.2 Autopsy (with Sleuth Kit Backend)", s_h2))
    story.append(Paragraph(
        "<b>Autopsy</b> is an open-source, extensible GUI platform built atop The Sleuth Kit. It organizes evidence into a Directory Tree, "
        "Result Viewer, and multi-tab Content Viewer (Hex, Strings, Indexed Text, Application). Through its <b>Ingest Module</b> pipeline "
        "(Keyword Search, Hash Lookup, PhotoRec Carver, File Type ID), Autopsy automatically indexes and searches slack space alongside "
        "active files. Investigators can inspect virtual <font face='Courier'>[Slack]</font> entries, tag findings, and generate structured "
        "HTML, Excel (XLSX), CSV, or Timeline reports. While Autopsy offers excellent automation for GUI users, large multi-terabyte "
        "images can experience Java/Solr indexing bottlenecks compared to lightweight CLI workflows.",
        s_body
    ))

    story.append(Paragraph("2.3 The Sleuth Kit (TSK)", s_h2))
    story.append(Paragraph(
        "<b>The Sleuth Kit</b> is a C-based open-source collection of command-line utilities (<font face='Courier'>mmls</font>, "
        "<font face='Courier'>fsstat</font>, <font face='Courier'>fls</font>, <font face='Courier'>istat</font>, "
        "<font face='Courier'>icat</font>, <font face='Courier'>blkls</font>) and Python bindings (<font face='Courier'>pytsk3</font>). "
        "TSK excels at surgical, scriptable slack extraction: <font face='Courier'>icat -s image.dd &lt;inode&gt;</font> dumps only the "
        "slack space of a specific file, while <font face='Courier'>blkls -s image.dd</font> extracts all slack space across an entire "
        "partition. Although TSK has no native GUI, hex visualization, or formatted PDF reporting, its Unix-style stdout streams integrate "
        "seamlessly with <font face='Courier'>strings</font>, <font face='Courier'>grep</font>, YARA, and <font face='Courier'>mactime</font>.",
        s_body
    ))

    # --- Side-by-Side Comparison Table ---
    story.append(Paragraph("2.4 Side-by-Side Tool Comparison", s_h2))
    comp_data = [
        [
            Paragraph("Capability", s_tbl_hdr),
            Paragraph("FTK / FTK Imager", s_tbl_hdr),
            Paragraph("Autopsy", s_tbl_hdr),
            Paragraph("The Sleuth Kit (TSK)", s_tbl_hdr),
        ],
        [
            Paragraph("License &amp; Cost", s_tbl_bold),
            Paragraph("FTK Imager: Freeware<br/>Full FTK: Commercial (High)", s_tbl_cell),
            Paragraph("Open-Source (Apache 2.0)<br/>Free", s_tbl_cell),
            Paragraph("Open-Source (CPL / IPL)<br/>Free", s_tbl_cell),
        ],
        [
            Paragraph("User Interface (UI)", s_tbl_bold),
            Paragraph("Multi-pane Windows GUI; intuitive Evidence Tree, File List, &amp; Hex/Properties panes.", s_tbl_cell),
            Paragraph("Cross-platform Java GUI; Directory Tree, Result Table, &amp; tabbed Content Viewers.", s_tbl_cell),
            Paragraph("Command-line only (CLI); zero GUI overhead; scriptable via Bash/PowerShell/pytsk3.", s_tbl_cell),
        ],
        [
            Paragraph("Slack Extraction", s_tbl_bold),
            Paragraph("Exports file slack via GUI; full FTK indexes &amp; carves slack automatically.", s_tbl_cell),
            Paragraph("Exposes slack via TSK backend; Ingest Modules scan slack during case load.", s_tbl_cell),
            Paragraph("Surgical extraction: <font face='Courier'>icat -s</font> (per-file) &amp; <font face='Courier'>blkls -s</font> (volume-wide).", s_tbl_cell),
        ],
        [
            Paragraph("Automation", s_tbl_bold),
            Paragraph("High in full FTK (batch jobs, KFF, dtSearch); low for slack in FTK Imager CLI.", s_tbl_cell),
            Paragraph("High via multi-threaded Ingest Modules &amp; Python/Java plugin APIs.", s_tbl_cell),
            Paragraph("Exceptional: ideal for automated DFIR triage pipelines, YARA, &amp; CI/CD scripts.", s_tbl_cell),
        ],
        [
            Paragraph("Slack Visualization", s_tbl_bold),
            Paragraph("Built-in Hex/ASCII viewer with clear Logical vs. Physical size &amp; offset markers.", s_tbl_cell),
            Paragraph("Hex, Strings, &amp; Indexed Text tabs with highlighted keyword hits in slack.", s_tbl_cell),
            Paragraph("None natively; requires piping raw output to <font face='Courier'>xxd</font>, <font face='Courier'>hexdump</font>, or <font face='Courier'>strings</font>.", s_tbl_cell),
        ],
        [
            Paragraph("Report Generation", s_tbl_bold),
            Paragraph("Full FTK: Rich HTML, PDF, XML reports. FTK Imager: Acquisition logs only.", s_tbl_cell),
            Paragraph("Built-in HTML, Excel (XLSX), CSV, Body File, &amp; KML/STIX case reports.", s_tbl_cell),
            Paragraph("Machine-readable TSV/bodyfiles (<font face='Courier'>fls -m</font>) for <font face='Courier'>mactime</font> timelines.", s_tbl_cell),
        ],
        [
            Paragraph("Best Use Case", s_tbl_bold),
            Paragraph("Enterprise investigations requiring fast indexed search &amp; courtroom-ready reports.", s_tbl_cell),
            Paragraph("Balanced GUI investigations, keyword triage, &amp; academic/SMB forensics.", s_tbl_cell),
            Paragraph("Headless servers, rapid batch triage, &amp; custom Python forensic tooling.", s_tbl_cell),
        ],
    ]
    comp_tbl = Table(comp_data, colWidths=[1.18 * inch, 2.03 * inch, 2.03 * inch, 2.02 * inch], repeatRows=1)
    comp_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ALT_ROW]),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(comp_tbl)

    # --- Section 3 ---
    story.append(PageBreak())
    story.append(Paragraph("3. Sample File System Slack Space Analysis", s_h1))
    story.append(Paragraph(
        "To demonstrate practical slack space recovery, a 1,048,576-byte (1 MB) raw FAT16 virtual disk image "
        "(<font face='Courier'>sample_disk.img</font>, volume label <font face='Courier'>FORENSICLAB</font>) was constructed with "
        "512-byte sectors and 8 sectors per cluster (4,096-byte clusters; Data Area starting at LBA 49). A prior sensitive file "
        "(<font face='Courier'>credentials_backup.txt</font>) occupying Cluster #3 was overwritten in-place by a smaller 612-byte "
        "active file (<font face='Courier'>REPORT.TXT</font>) without zero-filling the remaining sectors. Using a custom Python FAT16 "
        "parser (<font face='Courier'>slack_lab.py</font>) replicating FTK Imager and TSK <font face='Courier'>fls</font>/<font face='Courier'>icat -s</font> "
        "logic, all root directory entries were parsed to compute logical vs. physical allocations and extract non-zero slack bytes.",
        s_body
    ))

    # Recovery Findings Table
    lab_data = [
        [
            Paragraph("Filename", s_tbl_hdr),
            Paragraph("Cluster", s_tbl_hdr),
            Paragraph("Byte Offset", s_tbl_hdr),
            Paragraph("Logical Size", s_tbl_hdr),
            Paragraph("Physical Alloc", s_tbl_hdr),
            Paragraph("Total Slack", s_tbl_hdr),
            Paragraph("RAM Slack", s_tbl_hdr),
            Paragraph("File Slack", s_tbl_hdr),
            Paragraph("Non-Zero Recovered", s_tbl_hdr),
        ],
        [
            Paragraph("README.TXT", s_tbl_bold), Paragraph("2", s_tbl_cell), Paragraph("0x006200", s_tbl_cell),
            Paragraph("128 B", s_tbl_cell), Paragraph("4,096 B", s_tbl_cell), Paragraph("3,968 B", s_tbl_cell),
            Paragraph("384 B", s_tbl_cell), Paragraph("3,584 B", s_tbl_cell), Paragraph("0 B (Clean)", s_tbl_cell),
        ],
        [
            Paragraph("REPORT.TXT", s_tbl_bold), Paragraph("3", s_tbl_cell), Paragraph("0x007200", s_tbl_cell),
            Paragraph("612 B", s_tbl_cell), Paragraph("4,096 B", s_tbl_cell), Paragraph("3,484 B", s_tbl_cell),
            Paragraph("412 B", s_tbl_cell), Paragraph("3,072 B", s_tbl_cell), Paragraph("<b>282 B (Hit!)</b>", s_tbl_cell),
        ],
        [
            Paragraph("NOTES.TXT", s_tbl_bold), Paragraph("4", s_tbl_cell), Paragraph("0x008200", s_tbl_cell),
            Paragraph("1,420 B", s_tbl_cell), Paragraph("4,096 B", s_tbl_cell), Paragraph("2,676 B", s_tbl_cell),
            Paragraph("116 B", s_tbl_cell), Paragraph("2,560 B", s_tbl_cell), Paragraph("67 B (Hit)", s_tbl_cell),
        ],
        [
            Paragraph("CONFIG.INI", s_tbl_bold), Paragraph("5", s_tbl_cell), Paragraph("0x009200", s_tbl_cell),
            Paragraph("320 B", s_tbl_cell), Paragraph("4,096 B", s_tbl_cell), Paragraph("3,776 B", s_tbl_cell),
            Paragraph("192 B", s_tbl_cell), Paragraph("3,584 B", s_tbl_cell), Paragraph("32 B (Hit)", s_tbl_cell),
        ],
    ]
    lab_tbl = Table(
        lab_data,
        colWidths=[0.92*inch, 0.56*inch, 0.78*inch, 0.76*inch, 0.82*inch, 0.76*inch, 0.72*inch, 0.76*inch, 1.18*inch],
        repeatRows=1
    )
    lab_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("BACKGROUND", (0, 2), (-1, 2), WARN_BG),
        ("ROWBACKGROUNDS", (0, 1), (-1, 1), [colors.white]),
        ("ROWBACKGROUNDS", (0, 3), (-1, 4), [colors.white, ALT_ROW]),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(lab_tbl)
    story.append(Spacer(1, 6))

    fig2 = Image(str(FIG_DIR / "fig2_hex_dump_screenshot.png"), width=7.20 * inch, height=3.94 * inch)
    story.append(fig2)
    story.append(Paragraph(
        "Figure 2: Forensic Hex &amp; ASCII Inspector output of Cluster #3 (sample_disk.img) showing Logical EOF (0x007464), "
        "RAM Slack buffer leakage, and File Slack residual credentials.", s_cap
    ))

    fig3 = Image(str(FIG_DIR / "fig3_slack_distribution.png"), width=7.10 * inch, height=2.36 * inch)
    story.append(fig3)
    story.append(Paragraph("Figure 3: Cluster allocation vs. RAM/File Slack distribution and recovered non-zero bytes across sample_disk.img.", s_cap))

    # --- Section 4 ---
    story.append(Paragraph("4. Key Observations, Tool Performance &amp; Conclusion", s_h1))
    story.append(Paragraph(
        "<b>Recovered Artifacts (Cluster #3 — REPORT.TXT):</b> Despite <font face='Courier'>REPORT.TXT</font> having a benign "
        "logical size of 612 bytes, 3,484 bytes (85.1%) of Cluster #3 remained slack space. Inspection of Sector 1 "
        "(<font face='Courier'>0x007464–0x0075FF</font>, 412 B RAM Slack) revealed residual process metadata "
        "(<font face='Courier'>RAM_BUF:user=k.sharma;pid=4412;tty=pts/2;cmd=openssl enc -aes-256-cbc</font>). Inspection of Sector 2 "
        "(<font face='Courier'>0x007600+</font>, File Slack) recovered plaintext secrets from the overwritten "
        "<font face='Courier'>credentials_backup.txt</font>, including <font face='Courier'>CONFIDENTIAL_KEY=AKIAIOSFODNN7EXAMPLE9921</font>, "
        "<font face='Courier'>DB_HOST=10.24.88.14</font>, <font face='Courier'>PASS=Cobalt-Falcon-7492!</font>, and a reference to "
        "<i>Project Nightwatch</i>. Secondary hits were also recovered in <font face='Courier'>NOTES.TXT</font> (decommissioned staging IP) "
        "and <font face='Courier'>CONFIG.INI</font> (legacy SMTP password).",
        s_body
    ))
    story.append(Paragraph(
        "<b>Tool Performance &amp; Workflow Trade-offs:</b> In practice, <b>FTK Imager</b> provides the fastest interactive visual "
        "verification of single-cluster slack boundaries (comparable to Figure 2) without indexing overhead, whereas full <b>FTK</b> "
        "and <b>Autopsy</b> excel at automated keyword discovery across thousands of files—at the cost of higher RAM/CPU usage during "
        "initial ingestion. <b>The Sleuth Kit</b> delivers the highest throughput for scripted triage: running "
        "<font face='Courier'>blkls -s sample_disk.img | strings</font> extracts all 381 non-zero slack bytes across the volume in "
        "milliseconds. Finally, investigators must account for modern <b>anti-forensics and hardware realities</b>: SSDs with TRIM "
        "enabled, full-disk encryption, and secure-wipe utilities (e.g., <font face='Courier'>cipher /w</font>) significantly reduce "
        "persistent slack artifacts compared to traditional magnetic HDDs.",
        s_body
    ))
    story.append(Paragraph(
        "<b>Conclusion:</b> No single forensic tool dominates every phase of slack space analysis. A layered workflow—using "
        "<b>TSK</b> for rapid CLI extraction and timeline generation, <b>Autopsy</b> for automated multi-module indexing and reporting, "
        "and <b>FTK / FTK Imager</b> for targeted hex validation and enterprise case management—provides the most reliable and defensible "
        "forensic methodology.",
        s_body
    ))

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    print(f"Built {OUT_PDF}")


if __name__ == "__main__":
    build_pdf()
