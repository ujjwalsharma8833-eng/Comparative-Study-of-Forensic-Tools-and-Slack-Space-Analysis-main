"""
Forensic Slack Space Lab: Creates a raw FAT16 virtual disk image (sample_disk.img),
simulates file deletion and partial cluster reuse, and performs low-level slack
space parsing and recovery (mimicking TSK fls/icat/blkcat & FTK Imager).
"""

import struct
from pathlib import Path

SECTOR_SIZE = 512
SECTORS_PER_CLUSTER = 8
CLUSTER_SIZE = SECTOR_SIZE * SECTORS_PER_CLUSTER  # 4,096 bytes
TOTAL_SECTORS = 2048  # 1 MB raw disk image
RESERVED_SECTORS = 1
NUM_FATS = 2
SECTORS_PER_FAT = 8
ROOT_DIR_ENTRIES = 512
ROOT_DIR_SECTORS = (ROOT_DIR_ENTRIES * 32) // SECTOR_SIZE  # 32 sectors
DATA_START_SECTOR = RESERVED_SECTORS + (NUM_FATS * SECTORS_PER_FAT) + ROOT_DIR_SECTORS  # 49


def make_boot_sector() -> bytes:
    bpb = bytearray(SECTOR_SIZE)
    bpb[0:3] = b"\xEB\x3C\x90"
    bpb[3:11] = b"MSDOS5.0"
    struct.pack_into("<H", bpb, 11, SECTOR_SIZE)
    struct.pack_into("<B", bpb, 13, SECTORS_PER_CLUSTER)
    struct.pack_into("<H", bpb, 14, RESERVED_SECTORS)
    struct.pack_into("<B", bpb, 16, NUM_FATS)
    struct.pack_into("<H", bpb, 17, ROOT_DIR_ENTRIES)
    struct.pack_into("<H", bpb, 19, TOTAL_SECTORS)
    struct.pack_into("<B", bpb, 21, 0xF8)
    struct.pack_into("<H", bpb, 22, SECTORS_PER_FAT)
    struct.pack_into("<H", bpb, 24, 32)
    struct.pack_into("<H", bpb, 26, 64)
    struct.pack_into("<B", bpb, 36, 0x80)
    struct.pack_into("<B", bpb, 38, 0x29)
    struct.pack_into("<I", bpb, 39, 0x20261201)
    bpb[43:54] = b"FORENSICLAB"
    bpb[54:62] = b"FAT16   "
    bpb[510:512] = b"\x55\xAA"
    return bytes(bpb)


def make_dir_entry(name8: str, ext3: str, attr: int, start_cluster: int, size: int) -> bytes:
    entry = bytearray(32)
    entry[0:8] = name8.upper().ljust(8).encode("ascii")[:8]
    entry[8:11] = ext3.upper().ljust(3).encode("ascii")[:3]
    entry[11] = attr
    struct.pack_into("<H", entry, 26, start_cluster)
    struct.pack_into("<I", entry, 28, size)
    return bytes(entry)


def cluster_offset(cluster: int) -> int:
    sector = DATA_START_SECTOR + (cluster - 2) * SECTORS_PER_CLUSTER
    return sector * SECTOR_SIZE


def create_sample_image(img_path: Path) -> None:
    disk = bytearray(TOTAL_SECTORS * SECTOR_SIZE)
    disk[0:SECTOR_SIZE] = make_boot_sector()

    # Initialize FAT1 and FAT2
    fat = bytearray(SECTORS_PER_FAT * SECTOR_SIZE)
    struct.pack_into("<HHH", fat, 0, 0xFFF8, 0xFFFF, 0xFFFF)  # Cluster 0,1 reserved; Cluster 2 EOF
    struct.pack_into("<H", fat, 3 * 2, 0xFFFF)  # Cluster 3 EOF
    struct.pack_into("<H", fat, 4 * 2, 0xFFFF)  # Cluster 4 EOF
    struct.pack_into("<H", fat, 5 * 2, 0xFFFF)  # Cluster 5 EOF

    fat1_off = RESERVED_SECTORS * SECTOR_SIZE
    fat2_off = fat1_off + SECTORS_PER_FAT * SECTOR_SIZE
    disk[fat1_off:fat1_off + len(fat)] = fat
    disk[fat2_off:fat2_off + len(fat)] = fat

    # Root directory entries
    root_off = fat2_off + SECTORS_PER_FAT * SECTOR_SIZE
    entries = [
        make_dir_entry("README", "TXT", 0x20, 2, 128),
        make_dir_entry("REPORT", "TXT", 0x20, 3, 612),
        make_dir_entry("NOTES", "TXT", 0x20, 4, 1420),
        make_dir_entry("CONFIG", "INI", 0x20, 5, 320),
    ]
    for i, e in enumerate(entries):
        disk[root_off + i * 32:root_off + (i + 1) * 32] = e

    # Cluster 2: README.TXT (128 bytes)
    c2 = cluster_offset(2)
    readme = b"Evidence Disk Image - Forensic Slack Space Analysis Lab.\r\nVolume: FORENSICLAB (FAT16, 4KB clusters)\r\n"
    readme = readme.ljust(128, b" ")
    disk[c2:c2 + 128] = readme

    # Cluster 3: Previously held credentials_backup.txt (2,850 bytes), now overwritten by REPORT.TXT (612 bytes)
    c3 = cluster_offset(3)
    old_secret = (
        b"[ARCHIVED CREDENTIALS - DO NOT DISTRIBUTE]\r\n"
        b"DB_HOST=10.24.88.14\r\n"
        b"DB_USER=svc_forensics_prod\r\n"
        b"API_KEY=AKIAIOSFODNN7EXAMPLE9921\r\n"
        b"SSH_PASSPHRASE=Cobalt-Falcon-7492!\r\n"
        b"INTERNAL_MEMO: Project Nightwatch migration scheduled for 2026-12-05. "
        b"Legacy audit logs purged from primary partition; backup remains on vault-02.\r\n"
        b"ADMIN_EMAIL=secops-lead@corp.internal\r\n"
        b"SESSION_TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.residual_slack_payload\r\n"
    )
    # Place residual secret across sectors 2..7 (file slack) and RAM slack in sector 1
    disk[c3:c3 + len(old_secret)] = old_secret
    # Add simulated RAM slack in sector 1 (bytes 612..1023)
    ram_slack_data = b"\x00\x00RAM_BUF:user=k.sharma;pid=4412;tty=pts/2;cmd=openssl enc -aes-256-cbc\x00"
    disk[c3 + 612:c3 + 612 + len(ram_slack_data)] = ram_slack_data
    # Also place a distinct marker at sector 2 (offset 1024 in cluster 3) for clear file slack
    file_slack_msg = (
        b"---[RESIDUAL_FILE_SLACK_SECTOR_2]---\r\n"
        b"CONFIDENTIAL_KEY=AKIAIOSFODNN7EXAMPLE9921\r\n"
        b"DB_HOST=10.24.88.14 | PASS=Cobalt-Falcon-7492!\r\n"
        b"MEMO: Project Nightwatch vault-02 backup key\r\n"
        b"------------------------------------\r\n"
    )
    disk[c3 + 1024:c3 + 1024 + len(file_slack_msg)] = file_slack_msg

    # Write active REPORT.TXT (612 bytes) at start of Cluster 3
    report_text = (
        b"QUARTERLY SECURITY AUDIT SUMMARY\r\n"
        b"Date: 2026-12-01\r\n"
        b"Author: Security Operations\r\n"
        b"Status: Preliminary Draft\r\n\r\n"
        b"1. Scope: Review of workstation storage media and access controls.\r\n"
        b"2. Observations: Standard endpoint encryption is active on primary volumes.\r\n"
        b"3. Next Steps: Complete log correlation and archive finalized report.\r\n"
    )
    report_text = report_text.ljust(612, b" ")
    disk[c3:c3 + 612] = report_text

    # Cluster 4: NOTES.TXT (1,420 bytes) + residual slack
    c4 = cluster_offset(4)
    notes_slack = b"DELETED_NOTE: Temporary staging IP 192.168.50.201 decommissioned.\r\n"
    disk[c4 + 1536:c4 + 1536 + len(notes_slack)] = notes_slack
    notes = (b"Meeting notes: Reviewed firewall rules and incident response playbook. " * 21)[:1420]
    disk[c4:c4 + 1420] = notes

    # Cluster 5: CONFIG.INI (320 bytes) + residual slack
    c5 = cluster_offset(5)
    cfg_slack = b"OLD_SMTP_PASS=Summer2025!Relay\r\n"
    disk[c5 + 512:c5 + 512 + len(cfg_slack)] = cfg_slack
    cfg = b"[app]\nmode=production\nlog_level=INFO\nport=8443\n".ljust(320, b" ")
    disk[c5:c5 + 320] = cfg

    img_path.write_bytes(bytes(disk))


def analyze_image(img_path: Path) -> list[dict]:
    data = img_path.read_bytes()
    sector_size = struct.unpack_from("<H", data, 11)[0]
    spc = struct.unpack_from("<B", data, 13)[0]
    reserved = struct.unpack_from("<H", data, 14)[0]
    num_fats = struct.unpack_from("<B", data, 16)[0]
    root_entries = struct.unpack_from("<H", data, 17)[0]
    spf = struct.unpack_from("<H", data, 22)[0]
    cluster_bytes = sector_size * spc
    root_off = (reserved + num_fats * spf) * sector_size
    data_start_sec = reserved + num_fats * spf + (root_entries * 32) // sector_size

    results = []
    for i in range(root_entries):
        off = root_off + i * 32
        raw = data[off:off + 32]
        if raw[0] == 0x00:
            break
        if raw[0] == 0xE5 or raw[11] == 0x0F:
            continue
        name = raw[0:8].decode("ascii", errors="replace").strip()
        ext = raw[8:11].decode("ascii", errors="replace").strip()
        filename = f"{name}.{ext}" if ext else name
        start_cluster = struct.unpack_from("<H", raw, 26)[0]
        logical_size = struct.unpack_from("<I", raw, 28)[0]
        clusters_alloc = max(1, (logical_size + cluster_bytes - 1) // cluster_bytes)
        physical_size = clusters_alloc * cluster_bytes
        total_slack = physical_size - logical_size

        # RAM slack: remainder of the last occupied sector
        rem_in_sector = logical_size % sector_size
        ram_slack = (sector_size - rem_in_sector) if rem_in_sector != 0 else 0
        file_slack = total_slack - ram_slack

        c_off = (data_start_sec + (start_cluster - 2) * spc) * sector_size
        slack_bytes = data[c_off + logical_size:c_off + physical_size]
        non_zero = sum(1 for b in slack_bytes if b != 0)
        ascii_preview = "".join(chr(b) if 32 <= b < 127 else "." for b in slack_bytes[:520])

        results.append({
            "filename": filename,
            "cluster": start_cluster,
            "cluster_offset": c_off,
            "logical_size": logical_size,
            "physical_size": physical_size,
            "total_slack": total_slack,
            "ram_slack": ram_slack,
            "file_slack": file_slack,
            "non_zero_bytes": non_zero,
            "slack_preview": ascii_preview,
        })
    return results


if __name__ == "__main__":
    out_dir = Path(__file__).parent
    img = out_dir / "sample_disk.img"
    create_sample_image(img)
    findings = analyze_image(img)
    print(f"Created {img.name} ({img.stat().st_size:,} bytes)")
    print(f"{'File':<14} {'Clust':>5} {'Offset':>10} {'Logical':>8} {'Physical':>8} {'TotalSlack':>10} {'RAMSlack':>8} {'FileSlack':>9} {'NonZero':>7}")
    for f in findings:
        print(
            f"{f['filename']:<14} {f['cluster']:>5} 0x{f['cluster_offset']:06X} "
            f"{f['logical_size']:>8} {f['physical_size']:>8} {f['total_slack']:>10} "
            f"{f['ram_slack']:>8} {f['file_slack']:>9} {f['non_zero_bytes']:>7}"
        )
    # Save Cluster 3 slack space to recovered_slack.bin
    data = img.read_bytes()
    rep = next(x for x in findings if x["filename"] == "REPORT.TXT")
    slack_bin = data[rep["cluster_offset"] + rep["logical_size"]:rep["cluster_offset"] + rep["physical_size"]]
    (out_dir / "recovered_slack_cluster3.bin").write_bytes(slack_bin)
    print("\nRecovered REPORT.TXT slack preview:")
    print(rep["slack_preview"][:300])
