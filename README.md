# Comparative Study of Forensic Tools and Slack Space Analysis

**Unit 4 — Assignment 2** | Digital Forensics & Incident Response  
**Author:** Ujjwal Sharma 
**Report:** [`Unit4_Assignment2_Ujjwal.pdf`](./Unit4_Assignment2_Ujjwal.pdf) (4 pages)

---

## Overview

This repository contains a comparative study of three digital forensics tools—**AccessData FTK / FTK Imager**, **Autopsy**, and **The Sleuth Kit (TSK)**—focusing on their capabilities to recover, visualize, automate, and report on **file system slack space** (RAM slack and file/drive slack).

It also includes a reproducible hands-on lab on a 1 MB raw FAT16 virtual disk image (`sample_disk.img`) demonstrating how deleted/overwritten files leave recoverable artifacts in cluster slack space.

---

## Tools Compared

| Capability | FTK / FTK Imager | Autopsy | The Sleuth Kit (TSK) |
| :--- | :--- | :--- | :--- |
| **License** | FTK Imager: Freeware / FTK: Commercial | Open-Source (Apache 2.0) | Open-Source (CPL / IPL) |
| **UI** | Windows multi-pane GUI | Cross-platform Java GUI | Command-line (CLI) & `pytsk3` |
| **Slack Extraction** | GUI export; full FTK indexes & carves slack | TSK backend + automated Ingest Modules | `icat -s` (per-file), `blkls -s` (volume-wide) |
| **Automation** | Batch jobs, KFF, dtSearch (full FTK) | Multi-threaded Ingest Modules & plugins | High (Bash/PowerShell/Python pipelines) |
| **Visualization** | Built-in Hex/ASCII & size metadata | Hex, Strings, & Indexed Text tabs | Pipe to `xxd`, `hexdump`, or `strings` |
| **Reporting** | HTML, PDF, XML (full FTK) | HTML, XLSX, CSV, Body File, KML/STIX | TSV / bodyfile (`fls -m` + `mactime`) |

---

## Hands-On Slack Space Lab Findings (`sample_disk.img`)

- **Volume:** `FORENSICLAB` (FAT16, 1,048,576 bytes, 512 B/sector, 8 sectors/cluster = 4,096 B/cluster)
- **Primary Artifact (`REPORT.TXT`, Cluster #3, Offset `0x007200`):**
  - **Logical Size:** 612 B | **Physical Allocation:** 4,096 B | **Total Slack:** 3,484 B (412 B RAM Slack + 3,072 B File Slack)
  - **Recovered:** **282 non-zero bytes**, including residual process metadata in RAM slack and overwritten plaintext credentials/memos in File Slack (`recovered_slack_cluster3.bin`).
- **Secondary Hits:** `NOTES.TXT` (67 non-zero slack bytes) and `CONFIG.INI` (32 non-zero slack bytes).

---

## Repository Structure

```text
├── Unit4_Assignment2_Kartik.pdf   # Final 4-page comparative report
├── slack_lab.py                   # Creates sample_disk.img & extracts FAT16 slack space
├── generate_visuals.py            # Generates cluster anatomy, hex dump, & distribution figures
├── build_report.py                # Builds Unit4_Assignment2_Kartik.pdf via ReportLab
├── sample_disk.img                # 1 MB raw FAT16 virtual disk image
├── recovered_slack_cluster3.bin   # Extracted raw slack bytes from Cluster #3
└── figures/
    ├── fig1_slack_anatomy.png
    ├── fig2_hex_dump_screenshot.png
    └── fig3_slack_distribution.png
```

---

## Reproducing Locally

Requires Python 3.10+ with `matplotlib`, `pillow`, and `reportlab`:

```powershell
python slack_lab.py
python generate_visuals.py
python build_report.py
```
