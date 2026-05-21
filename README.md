# VIDEO_RECSYS

영화 추천 전용 FastAPI 서버입니다.

메인 백엔드 DB의 유저, 영화, 온보딩, 행동 데이터를 읽고 추천 후보를 생성합니다. 추천 서버가 직접 소유하는 테이블은 `recommendations`이며, 해당 테이블은 VIDEO_RECSYS의 Alembic migration으로 관리합니다.

## 디렉토리 구조

```text
VIDEO_RECSYS/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── cold_start.py
│   │       │   ├── interactions.py
│   │       │   └── recommendations.py
│   │       └── router.py
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── logging.py
│   ├── crud/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── utils/
│   └── main.py
├── worker/
│   ├── rec_pipeline.py
│   └── scheduler.py
├── alembic/
│   ├── versions/
│   └── env.py
├── assets/
│   └── ml_models/
├── logs/
├── Dockerfile.api
├── Dockerfile.worker
├── docker-compose.yml
├── alembic.ini
├── requirements.txt
├── .env.example
└── README.md
```

주요 역할:

- `app/main.py`: FastAPI 앱 엔트리포인트
- `app/api/v1/router.py`: v1 API router 조립
- `app/api/v1/endpoints/`: 추천 조회, 콜드스타트, 행동 반영 endpoint
- `app/core/config.py`: 환경 변수 설정
- `app/core/database.py`: DB/Redis 연결
- `app/models/`: 메인 백엔드 참조 ORM과 추천 서버 소유 ORM
- `app/crud/`: DB 읽기/쓰기 함수
- `app/services/`: 추천 생성/조회/행동 반영 비즈니스 로직
- `worker/rec_pipeline.py`: 장기 행동 기반 추천 후보 재계산
- `worker/scheduler.py`: 매일 정해진 시각에 worker 실행
- `alembic/`: `recommendations` 테이블 migration

## 환경 변수

`.env.example`을 복사해서 `.env`를 만듭니다.

```bash
cp .env.example .env
```

기본 로컬 포트:

```text
VIDEO_RECSYS API: 8001
VIDEO_RECSYS DB: 5435
VIDEO_RECSYS Redis: 6379
```

메인 백엔드와 별도 Docker Compose로 동시에 실행할 때는 포트 충돌을 피하기 위해 아래 기준을 사용합니다.

```text
VIDEO_BACK API: 8000
VIDEO_BACK DB: 5432
VIDEO_RECSYS API: 8001
VIDEO_RECSYS DB: 5435
```

## 실행 방법

이미지 빌드:

```bash
docker compose build
```

DB와 Redis 실행:

```bash
docker compose up -d db redis
```

추천 서버 migration 실행:

```bash
docker compose run --rm recsys-migrate
```

API 서버 실행:

```bash
docker compose up -d recsys-api
```

상태 확인:

```bash
curl http://127.0.0.1:8001/health
```

정상 응답:

```json
{"status":"ok"}
```

## API

### Health

```http
GET /health
```

### Cold Start

```http
POST /api/v1/cold-start
Content-Type: application/json
```

```json
{
  "user_id": 1
}
```

유저 온보딩 정보와 선호 영화 정보를 기반으로 초기 추천 후보군을 생성하고 `recommendations`에 저장합니다.

### Recommendations

```http
GET /api/v1/recommendations/{user_id}?mode=all&limit=10
GET /api/v1/recommendations/{user_id}?mode=subscribed_only&limit=10
```

응답은 추천 순서대로 정렬된 영화 ID 목록입니다.

```json
{
  "user_id": 1,
  "mode": "all",
  "movie_ids": [155, 299536, 299534]
}
```

### Interactions

```http
POST /api/v1/interactions
Content-Type: application/json
```

```json
{
  "user_id": 1,
  "movie_id": 155,
  "action": "passed"
}
```

지원 action:

```text
passed
pinned
watched
```

원본 행동 데이터 저장은 메인 백엔드가 담당합니다. 추천 서버는 전달받은 행동을 Redis 최근 행동/블랙리스트 캐시에 반영합니다.

## Worker

수동 실행:

```bash
docker compose run --rm recsys-worker python -m worker.rec_pipeline
```

scheduler 실행:

```bash
docker compose up -d recsys-worker-scheduler
```

scheduler 기본 정책:

```text
매일 06:00 Asia/Seoul 실행
```

worker는 장기 행동 신호가 있는 유저를 대상으로 추천 후보군을 재계산합니다.

후보 구성 목표:

```text
content: 300
collaborative: 100
explore: 100
```

worker 전체 동시 실행은 PostgreSQL advisory lock으로 방지합니다.

## Migration 책임

`recommendations` 테이블은 VIDEO_RECSYS가 관리합니다.

- VIDEO_RECSYS Alembic migration이 `recommendations`를 생성/변경합니다.
- 메인 백엔드는 `recommendations` migration에 관여하지 않습니다.
- 메인 백엔드 소유 테이블은 VIDEO_RECSYS migration이 생성하지 않습니다.

통합 실행 순서:

1. 메인 백엔드 DB 실행
2. 메인 백엔드 소유 테이블 준비
3. VIDEO_RECSYS migration 실행
4. VIDEO_RECSYS API/worker 실행

## 메인 백엔드에서 호출할 주소

로컬 브라우저 또는 host에서 호출:

```text
http://127.0.0.1:8001
```

VIDEO_BACK과 VIDEO_RECSYS를 별도 Compose로 동시에 실행할 때, VIDEO_BACK 컨테이너 내부에서 호출:

```text
http://host.docker.internal:8001
```

추후 같은 Docker network 또는 통합 Compose로 묶는 경우:

```text
http://recsys-api:8000
```
