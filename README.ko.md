# silverfox-campaign

[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · **한국어**

SilverFox / ValleyRAT(은호) 캠페인 정규화 데이터셋과 한 페이지짜리 정적 대시보드입니다.
모든 내용은 인계 폴더의 분석 문서에서 생성했습니다. 샘플도, C2 통신도, 피해자 데이터도 포함되지 않습니다.

## 구성

| 파일 | 설명 |
|---|---|
| `data/silverfox_campaign.json` | 정규화 데이터셋: IOC 65건(16개 유형), ATT&CK 기법 24건, 전달 체인 8단계, 인코딩 상수 5건 |
| `data/iocs.csv` | 평면 IOC 표(type / value / name / note / size / source) |
| `data/ttps.csv` | ATT&CK 매핑(tactic / technique id / technique / evidence) |
| `docs/index.html` | 단일 파일 대시보드 — IOC 검색·유형 필터, TTP, 체인, 상수 |

대시보드는 CSS/JS와 데이터를 모두 인라인으로 포함한 HTML 파일 하나입니다. 그대로 열거나 GitHub Pages에 올리면 됩니다.

## 사용법

```bash
python tools/build_dataset.py      # data/silverfox_campaign.json 과 CSV 생성
python tools/make_dashboard.py     # docs/index.html 생성
python tools/build_dataset.py --check
python tools/make_dashboard.py --check
python -m unittest discover -s tests -v
```

## 스키마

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

IOC 유형: `sha256`, `path`, `registry`, `registry_value`, `service`,
`scheduled_task`, `device`, `ioctl`, `ip`, `domain`, `url_path`, `user_agent`,
`export`, `pdb`, `mutex`, `guid`.

## 안전 안내

* 방어용 데이터셋만 포함하며 실행 파일·shellcode·페이로드는 없습니다.
* 게시된 IP는 보고서에 공개된 C2 하나뿐이며, 1,013개의 피해자 IP는 **게시하지 않습니다**.
* 프로토콜과 상수 설명만 있으며 C2에 접속하거나 페이로드를 실행하는 코드는 없습니다.

## 출처

SilverFox / ValleyRAT 전달 보고서(2026-12, §336–§365)와 IOC 목록
`SILVERFOX_IOC_LIST_20261217.md`를 통합한 것입니다.

## 라이선스

Apache-2.0
