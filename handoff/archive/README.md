# 데이터 작업 디렉터리

전처리와 YAMNet 첫 학습의 실행 순서는 [`TRAINING_GUIDE.md`](../TRAINING_GUIDE.md)를 따릅니다. 기본 명령은 고정 test를 제외한 개발 자료만 처리하며, 원본 파일은 보존합니다.

수집·가공 오디오를 넣기 전에 저장소의 [`DATASET_PLAN.md`](../DATASET_PLAN.md)와 아래 원칙을 확인하세요.

- `metadata/manifest.csv`에는 파일 ID, 라벨, 발생원/가정/세션 그룹, 녹음 조건, split, 권리·동의 상태를 기록합니다.
- `metadata/source_registry.csv`에는 외부 데이터 출처별 버전, 개별 파일 라이선스, attribution, 재배포/파생물 조건과 확인일을 기록합니다.
- `metadata/fsd50k_fire_alarm_candidates.csv`는 FSD50K 메타데이터에서 찾은 경보음 후보이며, 청취·검증 전에 학습 표본으로 취급하지 않습니다.
- `splits/`에는 그룹 단위 분할 결과만 저장합니다. 원본 파일·crop·증강본이 split 사이에 섞이지 않아야 합니다.
- 기본 보관처는 비공개 GitHub 저장소입니다. 비공개 저장소도 GitHub 서버에 보관되는 것이므로, 각 출처의 private/cloud storage 허용 조건과 참여자 동의를 확인한 파일만 올리세요.
- 조건이 불명확하거나 로컬 보관만 허용되는 원본은 `raw/private/`에 두세요. 이 폴더는 Git에서 제외됩니다.
- 외부 데이터 원본은 재배포하지 말고, 가능하면 원 제공처 다운로드 안내와 메타데이터만 기록하세요. Git LFS와 private 설정도 라이선스 이용 허가를 대신하지 않습니다.
- 직접 녹음한 자료는 동의·개인정보 검토를 마친 뒤 허용된 범위에서만 공유하세요.

오디오 원본은 `raw/private/`에 로컬 보관하며 Git에서 제외합니다.

초기 수집 단계에서는 FSD50K의 메타데이터, 라벨, 데이터셋 라이선스 설명만 `data/cache/FSD50K/`에 로컬 다운로드했습니다. 해당 캐시는 Git에서 제외됩니다. `metadata/fsd50k_fire_alarm_candidates.csv`에 13개 후보를 생성했으며, 아직 원본 파형을 수집하거나 청취 검증하지 않았습니다. 후보 목록은 아래 스크립트로 다시 만들 수 있습니다.

```powershell
& .\tools\extract_fsd50k_fire_alarm_candidates.ps1
```

## 2026-11-03 사용자 첨부 음원 추가

- 초인종 M4A 5개: `raw/private/doorbell/kr_user_doorbell_01.m4a`부터 `05.m4a`까지, `label=doorbell`.
- 도어락 MP3 7개: `raw/private/other/kr_user_doorlock_01.mp3`부터 `07.mp3`까지, `label=other`, `confuser_tags=door_lock`.
- 모두 `target_domain=ko_target`으로 등록했습니다. 아래 2026-11-08 확인에 따라 파일 단위 정답 라벨은 검수 완료이며, 현재 split은 버전별 분할 목록을 따릅니다. 원본 형식과 다운로드 폴더의 파일은 보존했습니다.
- 도어락 2번과 6번은 SHA-256이 동일합니다. 요청한 파일 7개를 모두 보관하되 6번의 `duplicate_of=kr-user-dl-02`로 표시하고 두 파일의 원본 녹음·분할 그룹을 동일하게 지정했습니다. 도어락 고유 파일 수는 6개이며 중복은 독립 학습·평가 표본 수에서 제외해야 합니다.
- `metadata/manifest.csv`와 `metadata/source_registry.csv`에는 새 음원과 기존 PC명 사본의 메타데이터를 통합했습니다. 기존 사본은 보존했으며, 기존 공유마당 행의 밀린 열과 기본 출처 목록의 빈 열 오류를 통합본에서 바로잡았습니다.
- 원래 파일명, 저장 경로, 해시, 길이의 대응표는 로컬 전용 `raw/private/import_20261103.json`에 있습니다. 새 음원의 출처·권리 조건은 제공되지 않아 미확인으로 기록했습니다.

## 2026-11-08 라벨 확인과 학습 프로토콜

- 사용자가 국내 음원 전체를 직접 청취·분류했고 정답 검수가 완료되었다고 확인했습니다. `label_review_status=verified_by_user`, 확인일 `2026-11-08`로 반영했습니다. 파일 단위 분류 검수 사실이며, 별도 시간 구간 주석을 새로 생성한 것은 아닙니다.
- 사용자가 국내 음원은 서로 다른 발생원에서 수집했다고 확인했습니다. 알려진 도어락 동일 파일 1개는 이 확인의 예외로 유지하고 학습·평가 목록에서 제외했습니다. 고유 국내 녹음은 초인종 20개, 화재경보 17개, 도어락 6개입니다. 가정·기기 ID가 실제로 기록되었다는 뜻은 아닙니다.
- 라벨 번호: `fire_alarm=0`, `doorbell=1`, `other=2`.
- 국내 고정 test는 초인종 4개, 화재경보 4개, 도어락 1개입니다. 나머지 국내 34개로 4-fold 개발 교차검증을 합니다. 해외/효과음 타깃 3개는 train에만 사용합니다.
- 주 manifest의 `split`은 fold 0의 보기입니다. 다른 fold와 최종 재학습에는 [버전별 split 목록](splits/ko-source-cv4-20261108-v1/)을 읽어야 합니다.
- ESC-50의 동일 원본 ID `209698`, `234879`가 기존 validation/test에 걸쳐 있어 validation 파일 2개를 test로 합쳤습니다. 현재 1,200/398/402이며, 원래 역할은 `upstream_split`에 보존했습니다. 노크의 원래 category인 `door_wood_knock`도 혼동음 태그에 포함했습니다. 공식 ESC-50 벤치마크 분할을 그대로 사용했다고 보고하면 안 됩니다.
- 학습 샘플링은 클래스별 1/3, 타깃 클래스 안에서 국내 원본 4배·보조 원본 1배를 시작안으로 합니다. `other` 안에서는 해외 일반 60%, 해외 혼동음 30%, 기존 국내 도어락 10%를 사용합니다. 검증 결과로 국내 가중치 1/2/4배를 비교하고, validation/test에는 이 가중치를 적용하지 않습니다.
- 이 변경은 라벨 검수와 분할 설계만 반영합니다. `privacy_review`와 권리·동의 열은 별도 의미이므로 자동 승인으로 변경하지 않았습니다.
- 재생성: `node tools/prepare_training_protocol.mjs`. 설정은 [training_protocol_v1.json](../config/training_protocol_v1.json), 상세 사용법은 [splits/README.md](splits/README.md)를 참고하세요. 기존 metadata 백업은 Git 제외 폴더 `raw/private/protocol_backup_20261108_v1/`에 있습니다.
