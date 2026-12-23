# silverfox-campaign

[English](README.md) · **简体中文** · [日本語](README.ja.md) · [한국어](README.ko.md)

SilverFox / ValleyRAT（银狐）战役数据集 + 单页静态看板。
全部内容由交付目录中的分析文档生成——不含样本、不连 C2、不含受害数据。

## 内容

| 文件 | 说明 |
|---|---|
| `data/silverfox_campaign.json` | 规范化数据集：65 条 IOC、16 种类型、24 条 ATT&CK 技术、8 段投递链、5 个编码常量 |
| `data/iocs.csv` | 扁平 IOC 表（type / value / name / note / size / source） |
| `data/ttps.csv` | ATT&CK 映射（tactic / technique id / technique / evidence） |
| `docs/index.html` | 单文件看板——可搜索/按类型筛选 IOC、浏览 TTP、投递链、编码常量 |

看板是单个自包含 HTML（内联 CSS/JS + 内嵌数据），直接双击打开即可，也可放到 GitHub Pages。

## 用法

```bash
python tools/build_dataset.py      # 生成 data/silverfox_campaign.json 与 CSV
python tools/make_dashboard.py     # 生成 docs/index.html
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

IOC 类型：`sha256`、`path`、`registry`、`registry_value`、`service`、
`scheduled_task`、`device`、`ioctl`、`ip`、`domain`、`url_path`、`user_agent`、
`export`、`pdb`、`mutex`、`guid`。

## 安全说明

* 仅防御性数据集，不含任何可执行文件、shellcode 或载荷。
* 只列出报告中已公开的 C2 地址；1,013 个受害 IP **不会**发布。
* 数据集只描述协议与常量，不含任何会连接 C2 或运行载荷的代码。

## 来源

综合自 SilverFox / ValleyRAT 投递报告（2026-12，§336–§365）与 IOC 清单
`SILVERFOX_IOC_LIST_20261217.md`。

## 许可

Apache-2.0
