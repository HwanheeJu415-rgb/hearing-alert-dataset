# Hearing Alert System 데이터와 학습 기록

캡스톤 음향 분류 프로젝트의 개인 비공개 저장소입니다. [팀 저장소의 Ubuntu 안내](https://github.com/kesjosh01/hearing-alert-system/blob/codex/hwanhee-model-training/ml/training/yamnet/UBUNTU.md)에 따라 `data/`와 `runs/`를 복원합니다.

| 경로 | 내용 |
| --- | --- |
| `data/raw/private/` | 수집 원본 47개. 초인종 22개, 화재경보 18개, 도어락 7개 |
| `data/metadata/` | 전체 manifest, 출처·라이선스 registry, ESC-50 manifest, FSD50K 후보 |
| `data/splits/` | 고정 test, 개발 4-fold, refit 및 그룹 샘플러 |
| `data/processed/yamnet_v1/` | 개발용 임베딩 `.npy` 1,635개, 임베딩·전처리 메타데이터, 추출 목록과 YAMNet 모델 식별 정보 |
| `runs/yamnet/` | Windows에서 남긴 실행 7개, Keras 체크포인트 8개 및 상세 지표·로그 |
| `handoff/archive/` | 초기 팀 공유 문서와 생성 스크립트, 첨부 음원 반입 기록 |
| `SHA256SUMS` | 데이터, 실행 기록과 이전 문서의 SHA-256 |

수집 원본 47개는 국내 대상 44개와 보조 출처 3개입니다. 국내 대상은 도어락 중복 1개를 제외하면 43개입니다. 중복 원본 파일은 보존하고 학습·평가 분할에서는 제외했습니다. 2026-11-09에 사용자가 YouTube 출처 32개와 첨부 음원 12개의 비공개 GitHub 보관 허용을 확인했습니다. 이 확인은 이 저장소의 비공개 보관 범위에 적용됩니다. 원본별 공개·재배포와 출처 기록은 manifest와 source registry를 따릅니다.

ESC-50 원본은 팀 저장소 안내에 지정된 공식 커밋에서 복원합니다. 학습 코드가 캐시를 읽을 때 임베딩과 원본 음원의 해시를 대조합니다.

Ubuntu에서 `git pull`로 이 저장소를 갱신하고 `sha256sum -c SHA256SUMS`를 실행합니다. [Ubuntu 복원 안내](https://github.com/kesjosh01/hearing-alert-system/blob/codex/hwanhee-model-training/ml/training/yamnet/UBUNTU.md)의 `cp -a "$dataset/data/." data/` 명령을 다시 실행하면 기존 프로젝트에도 캐시가 복원됩니다. 환경과 원본 경로가 준비되면 `prepare` 없이 `python -m sound_baseline train`을 실행할 수 있습니다. 고정 test 음원 411개의 특징은 최종 평가 단계에서 별도로 추출합니다.

## 2026-12-01 국내 사이렌 및 초인종 시연 세트

가정 초인종 AMR 1개를 추가해 위 초기 원본 47개와 합해 48개가 되었습니다. 국내 화재 음원 17개를 검토하고 3개에서 순수 사이렌의 반복 22주기를 추출했습니다. [선택 구간, 파형, 파일 목록과 학습 범위](data/domestic_siren_20261201/README.md)

[국내 화재 경보 확장 세트](data/domestic_alarm_full_20261201/README.md)는 17개 원본에서 선택한 경보 구간과 주기, 기존 초인종·기타 소리의 학습 목록을 제공합니다.
