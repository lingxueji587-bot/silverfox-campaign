# silverfox-campaign

**English** · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

Structured SilverFox / ValleyRAT campaign dataset + a one-page static dashboard.
Everything is generated from the analysis documents in the handoff folder — no
sample, no C2 traffic, no victim data.

## What it contains

| File | Content |
|---|---|
| `data/silverfox_campaign.json` | canonical dataset: 65 IOCs over 16 types, 24 ATT&CK techniques, 8 delivery-chain stages, 5 encoding constants |
| `data/iocs.csv` | flat IOC table (type, value, name, note, size, source) |
| `data/ttps.csv` | ATT&CK mapping (tactic, technique id, technique, evidence) |
| `docs/index.html` | single-file dashboard — search/filter IOCs, browse TTPs, chain, constants |

The dashboard is one self-contained HTML file (inline CSS/JS, embedded dataset),
so it works from disk or GitHub Pages with no build step at view time.

## Use

```bash
python tools/build_dataset.py      # writes data/silverfox_campaign.json + CSVs
python tools/make_dashboard.py     # writes docs/index.html
python tools/build_dataset.py --check
python tools/make_dashboard.py --check
python -m unittest discover -s tests -v
```

## Schema

```json
{
  "schema_version": "1.0",
  "family": "SilverFox / ValleyRAT",
  "generated": "2026-12-23",
  "sources": ["..."],
  "ioc_counts": {"sha256": 11, "path": 9, "...": "..."},
  "iocs": [{"type": "sha256", "value": "6D6BA2BC...", "name": "dpr8q2.exe", "size": 149320, "note": "...", "source": "..."}],
  "ttps": [{"tactic": "Execution", "technique_id": "T1059.003", "technique": "Windows Command Shell", "evidence": "..."}],
  "chain": [{"stage": "delivery", "name": "ZIP / LN download", "detail": "...", "sha256": null}],
  "encoding_constants": [{"name": "image_tail", "description": "..."}],
  "notes": {"defensive_use_only": true, "victim_ips_published": 0}
}
```

Types used: `sha256`, `path`, `registry`, `registry_value`, `service`,
`scheduled_task`, `device`, `ioctl`, `ip`, `domain`, `url_path`, `user_agent`,
`export`, `pdb`, `mutex`, `guid`.

## Safety

* Defensive dataset only — no executable, shellcode or payload is included.
* Only the C2 address that was published in the report is listed; the 1,013
  victim IP addresses are **not** published.
* The dataset describes the protocol and constants; it contains no code that
  contacts a C2 or runs a payload.

## Source

Synthesised from the SilverFox / ValleyRAT delivery report (2026-12, sections
§336–§365) and the IOC list `SILVERFOX_IOC_LIST_20261217.md`.

## License

Apache-2.0
