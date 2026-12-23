# silverfox-campaign

[English](README.md) · [简体中文](README.zh-CN.md) · **日本語** · [한국어](README.ko.md)

SilverFox / ValleyRAT（銀狐）キャンペーンの構造化データセットと、1 ページの静的ダッシュボードです。
内容はすべて引き継ぎフォルダの分析文書から生成しています。サンプルも C2 通信も被害者データも含みません。

## 内容

| ファイル | 内容 |
|---|---|
| `data/silverfox_campaign.json` | 正規化データセット：IOC 65 件（16 種別）、ATT&CK 技術 24 件、投递チェーン 8 段階、エンコード定数 5 件 |
| `data/iocs.csv` | IOC 一覧（type / value / name / note / size / source） |
| `data/ttps.csv` | ATT&CK マッピング（tactic / technique id / technique / evidence） |
| `docs/index.html` | 単一ファイルのダッシュボード（IOC の検索・種別フィルタ、TTP、チェーン、定数） |

ダッシュボードは CSS/JS もデータもインラインの 1 ファイルなので、そのまま開くか GitHub Pages に置くだけで動作します。

## 使い方

```bash
python tools/build_dataset.py      # data/silverfox_campaign.json と CSV を生成
python tools/make_dashboard.py     # docs/index.html を生成
python tools/build_dataset.py --check
python tools/make_dashboard.py --check
python -m unittest discover -s tests -v
```

## スキーマ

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

IOC 種別：`sha256`、`path`、`registry`、`registry_value`、`service`、
`scheduled_task`、`device`、`ioctl`、`ip`、`domain`、`url_path`、`user_agent`、
`export`、`pdb`、`mutex`、`guid`。

## 安全上の注意

* 防御目的のデータセットのみで、実行ファイル・shellcode・ペイロードは含みません。
* 掲載する IP は報告書で公開済みの C2 のみで、1,013 件の被害者 IP は**公開しません**。
* プロトコルと定数の記述のみで、C2 に接続またはペイロードを実行するコードは含みません。

## 出典

SilverFox / ValleyRAT 投递レポート（2026-12、§336–§365）および IOC リスト
`SILVERFOX_IOC_LIST_20261217.md` を統合したものです。

## ライセンス

Apache-2.0
