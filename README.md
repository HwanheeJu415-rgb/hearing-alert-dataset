# Hearing Alert System 데이터와 학습 기록

캡스톤 음향 분류 프로젝트의 개인 비공개 저장소입니다. [팀 저장소의 Ubuntu 안내](https://github.com/kesjosh01/hearing-alert-system/blob/codex/hwanhee-model-training/ml/training/yamnet/UBUNTU.md)에 따라 `data/`와 `runs/`를 복원합니다.

| 경로 | 내용 |
| --- | --- |
| `data/raw/private/` | 수집 원본 47개. 초인종 22개, 화재경보 18개, 도어락 7개 |
| `data/metadata/` | 전체 manifest, 출처·라이선스 registry, ESC-50 manifest, FSD50K 후보 |
| `data/splits/` | 고정 test, 개발 4-fold, refit 및 그룹 샘플러 |
| `runs/yamnet/` | Windows에서 남긴 실행 7개, Keras 체크포인트 8개 및 상세 지표·로그 |
| `handoff/archive/` | 초기 팀 공유 문서와 생성 스크립트, 첨부 음원 반입 기록 |
| `SHA256SUMS` | 데이터, 실행 기록과 이전 문서의 SHA-256 |

수집 원본 47개는 국내 대상 44개와 보조 출처 3개입니다. 국내 대상은 도어락 중복 1개를 제외하면 43개입니다. 중복 원본 파일은 보존하고 학습·평가 분할에서는 제외했습니다. 2026-11-09에 사용자가 YouTube 출처 32개와 첨부 음원 12개의 비공개 GitHub 보관 허용을 확인했습니다. 이 확인은 이 저장소의 비공개 보관 범위에 적용됩니다. 원본별 공개·재배포와 출처 기록은 manifest와 source registry를 따릅니다.

ESC-50 원본은 팀 저장소 안내에 지정된 공식 커밋에서 복원합니다. FFmpeg 변환 오디오와 YAMNet 임베딩 캐시는 학습 코드가 다시 만듭니다.

Ubuntu에서는 이 저장소 루트에서 `sha256sum -c SHA256SUMS`로 파일을 검증할 수 있습니다.
