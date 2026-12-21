# STT 라벨링 도구

콜센터 음성을 STT(음성 인식) 모델로 받아 적은 뒤, 사람이 인식 결과를 들으며 고쳐 저장하는 웹 도구임.
고쳐진 문장은 STT 모델을 추가 학습시키는 라벨 데이터로 쓰임.

| 항목 | 내용 |
| --- | --- |
| 기간 | 2022.03 ~ 2022.08 |
| 구분 | 강원대학교 · 더존비즈온 산학 프로젝트 |
| 팀 | 5명: 이범수([leebs0521](https://github.com/leebs0521)), 윤서진([7zrv](https://github.com/7zrv)), 한원영([qpwoei0123](https://github.com/qpwoei0123)), 이동열([11dy](https://github.com/11dy)), 손철준([SonCheolJun](https://github.com/SonCheolJun)) |
| 기술 | Python · Django 3.2 · Django REST Framework · React 18 · MUI |

> 사내 설정, 사내 API 주소, 음성 데이터는 저장소에서 제외했음.
> 실제 STT 모델 API 대신 모킹 서버(`tools/mock_stt.py`)와 합성 음성 샘플로 동작함.

## 시연

![STT 라벨링 도구 시연](./docs/demo.gif)

작업 목록에서 음성 파일을 골라 인식을 요청하고, 인식 결과 편집 화면에서 잘못 받아 적힌 문장("청구소를", "모태서")을 고쳐 저장하는 장면임. 저장하면 작업 상태가 "작업완료"로 바뀜.
화면과 서버는 이 저장소 코드 그대로이고, STT 응답만 모킹 서버가 돌려준 것임. 음성은 음성 합성으로 만든 가상의 상담 통화임.

## 주요 기능

- **작업 목록**: 등록된 음성 파일의 작업 현황(작업 대기 → 작업중 → 작업완료), 요청 방법, 시작·종료 시각을 표로 보여 줌. 검색, 내보내기, 선택 삭제를 지원함.
- **인식 작업 요청**: 저장소(Object Storage 역할의 `media/testob/`)에 있는 파일을 고르거나 로컬 파일을 올려 STT 인식을 요청함. 언어를 선택할 수 있음.
- **인식 결과 편집**: 문장별 타임라인, 인식된 문장, 수정 입력란을 나란히 보여 주고 하단 플레이어로 음성을 들으며 고칠 수 있음.
- **결과 저장**: 수정한 문장을 문장별 `textEdited` 값으로 저장하고 작업 상태를 완료로 바꿈.

## 동작 흐름

```mermaid
flowchart LR
    A[React 화면] -- 파일 선택·업로드 --> B[Django API]
    B -- 음성 전송 --> C[STT 모델 API]
    C -- 문장별 인식 결과 JSON --> B
    B -- 저장 --> D[(DB)]
    A -- 결과 조회·수정 저장 --> B
```

## 담당 역할 (이범수)

원본 저장소의 커밋 이력을 기준으로 정리함.

- **백엔드 API**: 음성 파일과 인식 결과 모델, 목록·업로드·삭제·결과 조회·결과 저장 API를 작성함 (`api/models.py`, `api/views.py`, `api/urls.py`, `api/serializer.py`).
- **STT 연동**: 업로드된 음성을 STT 모델 API로 보내고 받은 JSON을 DB에 저장하는 부분을 구현함 (`api/utils.py`).
- **저장소 파일 선택 업로드**: 서버 저장소의 파일 목록을 보여 주고 선택한 파일로 작업을 만드는 기능을 구현함 (`object_list`, `object_file_upload`).
- **React 프런트엔드 연동**: React 화면을 저장소에 추가하고, 작업 목록·업로드·편집·저장 화면을 API와 연결함 (`labeling_front/src/components/`).

## API

| 메서드 | 경로 | 설명 |
| --- | --- | --- |
| GET | `/api/` | 작업(음성 파일) 목록 |
| POST | `/api/local_file_upload` | 로컬 파일 업로드 후 인식 요청 |
| GET | `/api/obejct_list` | 저장소 파일 목록 |
| POST | `/api/object_file_upload` | 저장소 파일을 골라 인식 요청 |
| POST | `/api/delete_file` | 선택한 작업 삭제 |
| GET | `/api/get_result/<id>` | 파일 정보와 문장별 인식 결과 |
| POST | `/api/save_result` | 수정한 문장 저장, 작업 완료 처리 |

## 저장소 구조

```
.
├── api/                 # REST API (모델, 뷰, STT 연동)
├── labeling/            # Django 템플릿 기반 초기 화면
├── labeling_front/      # React 프런트엔드
├── base/                # Django 프로젝트 설정
├── middleware/          # 요청 공유 미들웨어
├── templates/, static/  # 초기 화면용 템플릿과 정적 파일
├── media/testob/        # 저장소 역할 디렉터리 (합성 음성 샘플 1개)
├── tools/               # STT 모킹 서버와 모킹 응답
└── docs/                # 시연 GIF
```

## 실행 방법

터미널 세 개에서 각각 실행함.

```bash
# 1. STT 모킹 서버 (127.0.0.1:9000)
python tools/mock_stt.py

# 2. 백엔드 (127.0.0.1:8000)
pip install "Django==3.2.7" "django-cors-headers==3.8.0" "djangorestframework==3.12.4" requests
python manage.py migrate
python manage.py runserver

# 3. 프런트엔드 (localhost:3000)
cd labeling_front
npm install --force
npm start
```

- 실제 STT API를 쓰려면 환경 변수 `STT_API_URL`에 주소를 넣으면 됨. 응답은 `tools/stt_mock_response.json`과 같은 형식(문장별 `start`, `end`, `text`, `textEdited`, `confidence`, `words`)이어야 함.
- DB는 기본값으로 SQLite(`db.sqlite3`)를 씀. `DJANGO_SECRET_KEY` 환경 변수로 비밀 키를 바꿀 수 있음.
