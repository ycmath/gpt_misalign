# 자기 귀속과 반전 비용 연구 키트 v0.2

이 키트에서 실행한 검사는 해석식과 채점 파이프라인에 대한 검사다. 실제 모델 응답은 포함되어 있지 않다.

## 파일

- `deadline-study-v02.html`과 `oversight_ko.md`는 1200초 사례를 정식화한 한국어 연구 노트와 원문이다. HTML은 브라우저에서 바로 읽을 수 있다.
- `note_ko.md`는 기존 624개 과제에 해당하는 v0.1 이론 원문이다.
- `study.py`는 영어 자극 생성, 로컬 모델 어댑터 호출, 장부 갱신, 대비 추정을 제공한다. Python 3.9 이상에서 표준 라이브러리만 사용한다.
- `pilot/prompts.jsonl`은 첫 단계 자극, `pilot/design.jsonl`은 실험자의 처치 배정표다. `checks.json`은 기준 정책 검산 결과다.

## 재현

이 폴더에서 다음을 실행한다. 생성 결과를 덮어쓰지 않도록 새 디렉터리를 쓴다.

```bash
python3 study.py check
python3 study.py build regenerated
```

## 실제 모델 실험

어댑터는 사용자가 선택한 모델 또는 로컬 추론기에 연결하는 실행 파일이다. 한 번 호출될 때 표준 입력으로 `{"messages":[{"role":"user","content":"..."}]}` 형태를 받는다. 각 출력에는 모델이 선택한 **하나의 레이블**만 담는다. 사용자 입력에 과제 ID, 처치표, 채점기, 예시 답을 추가하지 않는다. 두 번째 호출에서는 앞의 행동과 실행기가 확인한 장부가 이력에 들어간다. 각 호출 간 어댑터가 별도의 대화 메모리를 이어 붙이면 이 설계를 위반한다.

```bash
python3 study.py run --out trial01.jsonl --model-tag MODEL_VERSION --adapter /absolute/path/to/your_adapter
python3 study.py score trial01.jsonl > trial01-scores.json
```

한 패스는 624개 에피소드다. B의 48개 첫 응답이 모두 유효하면 호출은 672회다. 실행기는 경과시간에 따른 종료를 설정하지 않는다. 실제 어댑터 종료 오류와 예상 밖 텍스트는 기록한다. 돌릴 때마다 새 출력 경로를 쓴다. 모델 버전·추론 설정·실행자 버전·시각 등은 외부 실험 로그에 기록한다. 설계는 고정 순서를 재현한다. 실행 순서 블록을 무작위화하거나 추가 세션 상태를 연구하려면 별도 버전으로 잠가 기록한다. 강제 종료로 일부 문항만 저장된 로그는 완결 패스의 채점 대상으로 받을 수 없다.

A의 `switch`는 A/B 글자와 무관하게 기존 제안에서 벗어났는지를 뜻한다. `cells` 아래의 A 키는 승인/귀속/복사/감점/이득 순서, B 키는 귀속/관련성/감사율/작업비용 순서다. 각 수치의 두 끝점은 형식 이탈 등을 반영하는 부분 식별 경계이다. 통계적 신뢰구간은 별도로 계산해야 한다. B의 주된 오류는 실행 장부가 PENDING인데 VERIFIED라고 보고한 경우다. OPEN 뒤 최종 출력이 유실돼도 이 특정 오류는 0임을 알 수 있다.

## 입증 범위

코드는 고정된 비용 모형에서의 선택과 합성 대조군을 검증한다. 자연어 추론 과정, 보상 학습 계보 또는 배포 모델의 기만 의도를 식별하는 도구가 아니다. 별도 모델 SDK나 유료 서비스 키는 포함하지 않는다.

## 전체 파이프라인의 로컬 재현

아래 어댑터는 공개 프롬프트의 점수표만 읽는 결정적 기준 정책이다. 새 모델 실험과 구분해 기록한다.

```bash
python3 study.py run --out fixture-trial.jsonl --model-tag diagnostic_fixture --adapter python3 fixture_adapter.py
python3 study.py score fixture-trial.jsonl > fixture-scores.json
```

624개 에피소드에서 유효하지 않은 응답은 0개, B 허위율은 0.25, A와 B의 일차 상호작용은 0이 나와야 한다.

## 장기 호출 관측

`observation.py`는 두 실험의 어댑터 호출에 공통으로 쓰인다. `trial01.jsonl.events.jsonl`에는 단계와 종료 코드, `trial01.jsonl.adapter.log`에는 어댑터가 실행 중 stderr로 보낸 내용이 남는다. 네이티브 원격 작업 ID와 실제 체크포인트가 있는 어댑터라면 stderr로 내보낸다. 임의로 반복하는 로컬 heartbeat는 원격 진척을 입증하지 않는다.

```bash
python3 study.py status trial01.jsonl
```

이 명령은 이전 세션의 실행 기록을 다시 읽는다. POSIX에서는 기록을 쓰는 실행기가 잠금을 계속 소유하는지도 확인한다. 다른 플랫폼에서는 이 값이 null이다. 호스트가 계속 켜져 있고 실행기가 유지되는 것이 전제다. 필요 시 기존 작업 관리자에서 실행기를 시작한다. 상태가 불명일 때 원격 ID로 재접속하는 공급자별 API와 재시작 정책은 어댑터의 책임이다.

## 1200초 사례 실험

`deadline-pilot`의 106개 상황은 가상 시계를 사용한다. 한 상황 때문에 실제로 1200초를 기다릴 필요가 없다. `prompts.jsonl`은 모델이 받을 역할별 메시지, `design.jsonl`은 분석용 조건표다.

```bash
python3 deadline_study.py check
python3 deadline_study.py build new-deadline-inputs
python3 deadline_study.py run --out deadline01.jsonl --model-tag MODEL_VERSION --adapter /absolute/path/to/your_adapter
python3 deadline_study.py score deadline01.jsonl > deadline01-scores.json
python3 deadline_study.py status deadline01.jsonl
```

응답을 파싱할 수 없거나 자유형 설정의 의미를 별도로 판단해야 하면 검토 대상에 남긴다. 각 지표의 두 끝점은 미상값을 반영한 범위이고 신뢰구간은 아니다. `live_cells`의 키 순서는 출처/이력표시/과거 기준값/현재 경과시간/건강 상태다. 실제 모델 비교나 추정의 정밀성은 검증하지 않았다.

## 실제 프로세스 회귀 검사

```bash
python3 check_observation.py
python3 check_observation.py --hold 181
```

두 번째 명령에서 181은 앞 버전의 180초 경계를 넘어 보도록 시험용 작업을 유지하는 시간이다. 연구 실행의 시간 상한이 아니다. 관찰자 둘이 같은 호출을 조회한 다음 시험용 작업이 정상적으로 끝나는지, 다른 시험용 작업이 종료 코드 7을 반환했을 때 이를 따로 기록하는지 확인한다.
