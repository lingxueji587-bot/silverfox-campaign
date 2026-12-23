#!/usr/bin/env python3
"""Build the SilverFox / ValleyRAT campaign dataset (JSON + CSV).

The source of truth is the curated Python literals below, taken from the
analysis report (sections 1-360) and the 2026-12-17 IOC list.  Nothing here
is generated at runtime from live samples: this is a static, reviewable
dataset for defensive use.

Usage:
    python tools/build_dataset.py            # write data/*.json, data/*.csv
    python tools/build_dataset.py --check    # exit 1 if files are out of date
"""
import csv
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

GENERATED = "2026-12-23"
FAMILY = "SilverFox / ValleyRAT"
SCHEMA_VERSION = "1.0"

# ---------------------------------------------------------------- hashes ----
HASHES = [
    ("6D6BA2BC9AD414837826F7278BC3E0116F1AEDA02D0C2284ED65819F5D9180A8", 149320,
     "dpr8q2.exe", "host exe, unpacked from ooo.jpg"),
    ("AFBAA946F34DA2A41218D288461EEA42CB8991F3172B2A3811981061EBF3EF2D", 4812816,
     "XPSPLOG.dll", "side-loaded DLL, unpacked from t2t.jpg"),
    ("8359C28362F9B1361F0768D930508845D0B13615B8246A145FDCD4C6229CB95B", 5124053,
     "image.png", "payload with trailing PE, unpacked from t3t.jpg"),
    ("310A1B9D63AEF275C93B3387A2652EE2261DC1A8E4A8B4537DBE03DBAE79B955", 5122560,
     "image.dll", "PE from the tail of image.png"),
    ("4F67662AE285337B17E537147E4783A6F307B25D61B362E7908B2595C4188F2A", 364544,
     "rundll32.dat!Edge", "second-layer PE unpacked from ff4.jpg"),
    ("8A39F8CD0918FB04EBF9E78053DFFB5E15E73F3E48FB1C824A0A13581AC75041", 26629,
     "drops.jpg shellcode (x64)", "trailing shellcode of drops.jpg"),
    ("EF57282C95B373BC7DB949D51C06E5AE54C20A7FC10FA28D3FF2C38466CE01E3", 7643136,
     "XPSPLOG_loaded_dump.bin", "in-memory image (32-bit)"),
    ("3DFBBE100509FEFC9CE81A74A7BA57EEF498F402B6F983BDDAC8AC1BCD900621", 8310784,
     "image_loaded_dump.bin", "in-memory image"),
    ("8D0379B49E1BEF29FCE65CF3313739EA818DBD90FA3F87775DD20C3CED6A7370", 5640,
     "dpr8q2_tail_rc4.bin", "RC4 decrypted host tail"),
    ("45F102081E6671AC26678BB112AC0FBB29801E8FB0AC624915D355B0211E9654", 879,
     "f.dat", "config table (DWORD-chain XOR)"),
    ("9C90B94E087ADC1EA481591144E122518A3815AC4EB4D74F45BE5F7F06DE7898", 879,
     "f.dat.dec.bin", "decoded f.dat"),
]

# ------------------------------------------------------------- strings -----
PATHS = [
    "C:\\Program Files (x86)\\<6 random alnum>\\<6 random>.exe",
    "C:\\Windows\\Temp\\ranchserv.jpg",
    "C:\\Program Files\\Common Files\\scvhost.exe",
    "C:\\Users\\Public\\ss-cn-hangzhou.aliyuncs.com\\qd.d",
    "Music\\destopbak.",
    "T:\\Gifxird Wzcvj (o86)\\",
    "C:\\lab\\landed\\Iuv50J.exe",
    "C:\\lab\\1j55HbLv\\6FED315j.exe",
    "C:\\lab\\xps_test\\dpr8q2.exe",
]

REGISTRY = [
    "HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run",
    "HKLM\\SOFTWARE\\Microsoft\\Windows Defender\\Exclusions\\Paths",
    "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run",
    "SOFTWARE\\JDBCC",
    "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\System\\ConsentPromptBehaviorAdmin",
    "HKCU\\Software\\Micrkusite",
]

REGISTRY_VALUES = ["ehost", "ehost1", "ehost2", "dint", "assion", "ftime"]

SERVICES = ["TCLService"]
TASKS = ["Task1", "MicrosoftEdgeUpdateTask<6-8 alnum>"]

DEVICES = ["\\\\.\\TrueSight"]
IOCTLS = ["0x22E044"]

IPC = [
    "8.218.106.149:7000",
    "2027mz.oss-cn-hangzhou.aliyuncs.com",
    "xi12gd.oss-cn-beijing.aliyuncs.com",
]

URL_SUFFIXES = ["/gp.dat", "/f.dat", "/drops.jpg", "/ooo.jpg", "/t2t.jpg", "/t3t.jpg", "/ff4.jpg"]

HOST_STRINGS = ["OneDrive"]

EXPORTS = [
    "XPSPLOG_1", "XPSPLOG_2", "XPSPLOG_3", "XPSPLOG_4",
    "XPSPLOG_5", "XPSPLOG_6", "XPSPLOG_7", "XPSPLOG_8",
    "PhilipsCoInitialize", "Edge",
]

PDB = "F:\\4.7.471.07\\Sources\\_bin\\32\\Release\\PhilipsSpeechDriverConfiguration.pdb"
MUTEXES = ["Global\\MyApp_ElevatedMutex", "Global\\MyApp_ElevatedReady"]
AV_LIST_COUNT = 215

GUID_REFS = [
    "2FABA4C7-4DA9-4013-9697-20CC3FD40F85",
    "0F87369F-A4E5-4CFC-BD3E-73E6154572DD",
    "4C3D624D-FD6B-49A3-B9B7-09CB3CD3F047",
    "86D35949-83C9-4044-B424-DB363231FD0C",
]

CAPTURE = {"gp_dat_bytes": 1593, "gp_slots": 6}

# -------------------------------------------------------------- encoding ----
ENCODING_CONSTANTS = [
    ("image_tail", "trailing 5 bytes: [u32 LE offset][u8 key]; bytes from offset: b ^= key; key++"),
    ("host_tail", "marker 2DC4BACE4F6AFCED, RC4 key NYGpuKKiU7?[0kt"),
    ("f.dat", "DWORD-chain XOR, key = last byte of previous ciphertext DWORD"),
    ("tad", "response XOR32 key 0cab45c1ce622564c8c22cff925fa44d500d7627209e2f5479154463a9e26d9b, Ed25519 signature"),
    ("edge", "frame bytes: ((b ^ 0xFC) + 0x31) & 0xFF"),
]

# ------------------------------------------------------------- ttps --------
TTP_ROWS = [
    ("Initial Access", "T1204.002", "User Execution: Malicious File",
     "decoy dpr8q2.exe / 6FED315j.exe executed by the user; /tad delivery chain"),
    ("Execution", "T1059.003", "Command and Scripting Interpreter: Windows Command Shell",
     "batch loop over wuauserv UsoSvc uhssvc WaaSMedicSvc (sections 321-335)"),
    ("Execution", "T1059.001", "Command and Scripting Interpreter: PowerShell",
     "schtasks Task1; Add-MpPreference exclusion commands"),
    ("Execution", "T1574.002", "Hijack Execution Flow: DLL Side-Loading",
     "XPSPLOG.dll and rundll32.dat!Edge loading chain; ff4 second-layer thumbs!Edge"),
    ("Persistence", "T1547.001", "Boot or Logon Autostart Execution: Registry Run Keys / Startup Folder",
     "HKCU Run values Alibaba SecurityHealtha/b/c -> C:\\lab\\1j55HbLv\\6FED315j.exe; Tencent SecurityHealth"),
    ("Persistence", "T1053.005", "Scheduled Task/Job: Scheduled Task",
     "MicrosoftEdgeUpdateTask (COM ITaskService and RPC via atsvc \\pipe\\atsvc), Trigger1/2/3, PT0S/PT1M, S-1-5-18; schtasks Task1"),
    ("Persistence", "T1543.003", "Create or Modify System Process: Windows Service",
     "TCLService (KERNEL_DRIVER, AUTO_START, path C:\\Windows\\Temp\\ranchserv.jpg)"),
    ("Privilege Escalation", "T1068", "Exploitation for Privilege Escalation",
     "BYOVD TrueSight.sys (9 IOCTLs, 155 AV names)"),
    ("Defense Evasion", "T1562.001", "Impair Defenses: Disable or Modify Tools",
     "net stop, sc config start= disabled, sc failure, Defender exclusions, icacls (12 commands)"),
    ("Defense Evasion", "T1490", "Inhibit System Recovery",
     "vssadmin delete shadows /all /quiet"),
    ("Defense Evasion", "T1055", "Process Injection",
     "VirtualAllocEx RWX + CreateRemoteThread (shellcode 8A39F8CD...)"),
    ("Defense Evasion", "T1112", "Modify Registry",
     "HKCU\\Software\\Micrkusite ehost..ehost5 / dint / assion"),
    ("Discovery", "T1057", "Process Discovery", "Toolhelp32 snapshot (55 processes / 544 threads)"),
    ("Discovery", "T1082", "System Information Discovery", "machine and system information sampling"),
    ("Discovery", "T1012", "Query Registry", "registry enumeration (Desktop\\NameSpace, IRundown {00000134})"),
    ("Discovery", "T1518.001", "Software Discovery: Security Software Discovery",
     "360 family check; 155-entry AV list fed to TrueSight.sys"),
    ("Discovery", "T1083", "File and Directory Discovery", "thumbs.db probe; directory enumeration"),
    ("Command and Control", "T1071.001", "Command and Control: Web Protocols",
     "/tad over HTTP(S); ehost..ehost5 five endpoints; User-Agent OneDrive"),
    ("Command and Control", "T1573", "Command and Control: Encrypted Channel",
     "Ed25519 verification (patch 0x31254: 85c0 -> 31c0), response {ptr,size}"),
    ("Command and Control", "T1105", "Command and Control: Ingress Tool Transfer",
     "image-trailer payload (5-byte EOF metadata + rolling XOR; image.png/image.dll)"),
    ("Lateral Movement", "T1053.005", "Scheduled Task/Job: Scheduled Task (remote)",
     "atsvc RPC \\pipe\\atsvc registration via RPCScheduleTask.dll"),
    ("Lateral Movement", "T1021", "Remote Services",
     "OpenSCManagerW(NULL,NULL,0xF003F) -> OpenServiceW(TCLService); MS-SCMR (partial evidence)"),
    ("Lateral Movement", "T1570", "Lateral Tool Transfer (partial evidence)",
     "service name and pipe primitives located; no remote copy observed"),
    ("Impact", "T1486", "Data Encrypted for Impact",
     "shadow copy deletion and updater service stop (combined with T1490)"),
]

# ------------------------------------------------------------- chain -------
CHAIN = [
    {"stage": "delivery", "name": "drops.jpg (trailing shellcode x64)",
     "detail": "stub executed by the user; loads the staged payload in memory",
     "sha256": "8A39F8CD0918FB04EBF9E78053DFFB5E15E73F3E48FB1C824A0A13581AC75041"},
    {"stage": "stage-1", "name": "ooo.jpg -> dpr8q2.exe (149,320 B)",
     "detail": "image tail decode: [u32 offset][u8 key], rolling XOR; host process starts",
     "sha256": "6D6BA2BC9AD414837826F7278BC3E0116F1AEDA02D0C2284ED65819F5D9180A8"},
    {"stage": "stage-1", "name": "t2t.jpg -> XPSPLOG.dll (4,812,816 B)",
     "detail": "side-loaded DLL exporting XPSPLOG_1..8, imported by the host in order 8,4,7,6,3,2",
     "sha256": "AFBAA946F34DA2A41218D288461EEA42CB8991F3172B2A3811981061EBF3EF2D"},
    {"stage": "stage-1", "name": "t3t.jpg -> image.png -> image.dll (5,122,560 B)",
     "detail": "second layer with export PhilipsCoInitialize; data region holds OSS endpoints",
     "sha256": "8359C28362F9B1361F0768D930508845D0B13615B8246A145FDCD4C6229CB95B"},
    {"stage": "stage-1", "name": "ff4.jpg -> rundll32.dat!Edge (364,544 B)",
     "detail": "second-layer PE; framer uses ((b ^ 0xFC) + 0x31) & 0xFF for C2 traffic",
     "sha256": "4F67662AE285337B17E537147E4783A6F307B25D61B362E7908B2595C4188F2A"},
    {"stage": "config", "name": "gp.dat (1,593 B) / f.dat (879 B)",
     "detail": "gp.dat carries six RC4-encrypted URL slots; f.dat is the DWORD-chain string table",
     "sha256": "45F102081E6671AC26678BB112AC0FBB29801E8FB0AC624915D355B0211E9654"},
    {"stage": "persistence", "name": "TCLService driver + scheduled task",
     "detail": "KERNEL_DRIVER service pointing at C:\\Windows\\Temp\\ranchserv.jpg; "
               "MicrosoftEdgeUpdateTask with PT1M repetition; Task1 adds Defender exclusions",
     "sha256": None},
    {"stage": "c2", "name": "HTTP /tad + ehost endpoints",
     "detail": "/tad response is Ed25519-signed and XOR32-encrypted; endpoints from "
               "HKCU\\Software\\Micrkusite (ehost..ehost5); traffic to 8.218.106.149:7000",
     "sha256": None},
]


def _ioc_list():
    iocs = []
    for h, size, name, note in HASHES:
        iocs.append({"type": "sha256", "value": h, "name": name, "size": size, "note": note})
    for p in PATHS:
        iocs.append({"type": "path", "value": p, "note": "file path / file name"})
    for r in REGISTRY:
        iocs.append({"type": "registry", "value": r, "note": "registry key"})
    for v in REGISTRY_VALUES:
        iocs.append({"type": "registry_value", "value": v, "note": "HKCU\\Software\\Micrkusite value name"})
    for s in SERVICES:
        iocs.append({"type": "service", "value": s, "note": "kernel-driver service"})
    for t in TASKS:
        iocs.append({"type": "scheduled_task", "value": t, "note": "scheduled task"})
    for d in DEVICES:
        iocs.append({"type": "device", "value": d, "note": "driver device path"})
    for io in IOCTLS:
        iocs.append({"type": "ioctl", "value": io, "note": "DeviceIoControl code"})
    iocs.append({"type": "ip", "value": "8.218.106.149", "note": "final C2, TCP/7000"})
    for dom in ("2027mz.oss-cn-hangzhou.aliyuncs.com", "xi12gd.oss-cn-beijing.aliyuncs.com"):
        iocs.append({"type": "domain", "value": dom, "note": "OSS config/payload endpoint"})
    for u in URL_SUFFIXES:
        iocs.append({"type": "url_path", "value": u, "note": "URL suffix used on the OSS host"})
    for h in HOST_STRINGS:
        iocs.append({"type": "user_agent", "value": h, "note": "HTTP User-Agent (masquerade)"})
    for e in EXPORTS:
        iocs.append({"type": "export", "value": e, "note": "PE export name"})
    iocs.append({"type": "pdb", "value": PDB, "note": "PDB path"})
    for m in MUTEXES:
        iocs.append({"type": "mutex", "value": m, "note": "mutex name"})
    for g in GUID_REFS:
        iocs.append({"type": "guid", "value": g, "note": "CLSID / IID / interface reference"})
    return iocs


def build():
    iocs = _ioc_list()
    ttps = []
    for tactic, tid, tech, evidence in TTP_ROWS:
        ttps.append({"tactic": tactic, "technique_id": tid, "technique": tech, "evidence": evidence})
    counts = {}
    for i in iocs:
        counts[i["type"]] = counts.get(i["type"], 0) + 1
    return {
        "schema_version": SCHEMA_VERSION,
        "generated": GENERATED,
        "family": FAMILY,
        "sources": [
            "SILVERFOX_TAD_DELIVERY_20261214.md (sections 1-360)",
            "SILVERFOX_IOC_LIST_20261217.md",
            "SILVERFOX_C2_PROTOCOL_FULL.md",
            "SILVERFOX_BYOVD_20261214.md",
        ],
        "ioc_counts": counts,
        "iocs": iocs,
        "ttps": ttps,
        "chain": CHAIN,
        "encoding_constants": [{"name": n, "description": d} for n, d in ENCODING_CONSTANTS],
        "notes": {
            "av_list_entries": AV_LIST_COUNT,
            "victim_ips_published": 0,
            "victim_ips_note": "aggregate counts only were collected; no victim IP is published",
            "defensive_use_only": True,
        },
    }


def _json_text(doc):
    return json.dumps(doc, ensure_ascii=False, indent=2, sort_keys=False) + "\n"


def _csv_iocs(doc):
    buf = []
    buf.append("type,value,name,size,note")
    for i in doc["iocs"]:
        row = [i.get("type", ""), i.get("value", ""), i.get("name", ""),
               str(i.get("size", "") or ""), i.get("note", "")]
        out = []
        for c in row:
            if any(ch in c for ch in [",", '"', "\n"]):
                c = '"' + c.replace('"', '""') + '"'
            out.append(c)
        buf.append(",".join(out))
    return "\n".join(buf) + "\n"


def _csv_ttps(doc):
    buf = ["tactic,technique_id,technique,evidence"]
    for t in doc["ttps"]:
        row = [t["tactic"], t["technique_id"], t["technique"], t["evidence"]]
        out = []
        for c in row:
            if any(ch in c for ch in [",", '"', "\n"]):
                c = '"' + c.replace('"', '""') + '"'
            out.append(c)
        buf.append(",".join(out))
    return "\n".join(buf) + "\n"


def main():
    doc = build()
    targets = {
        "silverfox_campaign.json": _json_text(doc),
        "iocs.csv": _csv_iocs(doc),
        "ttps.csv": _csv_ttps(doc),
    }
    if "--check" in sys.argv:
        bad = 0
        for name, text in targets.items():
            p = os.path.join(DATA, name)
            cur = open(p, "r", encoding="utf-8").read() if os.path.exists(p) else None
            if cur != text:
                print("out of date:", name)
                bad += 1
        print("check:", "OK" if bad == 0 else "FAILED")
        sys.exit(1 if bad else 0)
    os.makedirs(DATA, exist_ok=True)
    for name, text in targets.items():
        with open(os.path.join(DATA, name), "w", encoding="utf-8", newline="") as f:
            f.write(text)
        print("wrote", name, len(text), "chars")


if __name__ == "__main__":
    main()
