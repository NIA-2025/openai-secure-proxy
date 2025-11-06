# 1. Python 공식 이미지 (3.11 버전)를 기반으로 사용
# Cloud Run을 위해 경량화된 slim 버전을 사용하는 것이 효율적입니다.
FROM python:3.11-slim

# 2. 작업 디렉토리를 /app으로 설정
# 모든 명령어(COPY, RUN, CMD)는 이 디렉토리를 기준으로 실행됩니다.
WORKDIR /app

# 3. requirements.txt 복사 및 의존성 설치
# requirements.txt 파일과 그 파일이 사용하는 라이브러리를 설치합니다.
# 이 단계는 Docker 빌드 시 캐싱에 유리합니다.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. 소스 코드 복사
# 작성한 main.py와 기타 파일들을 /app 디렉토리로 복사합니다.
COPY . .

# 5. 서버가 수신할 포트 환경 변수를 설정
# Cloud Run은 런타임 시 이 포트로 트래픽을 보냅니다.
ENV PORT 8080

# 6. 컨테이너가 시작될 때 실행할 명령어 정의
# Flask 앱을 Gunicorn(프로덕션용 WSGI 서버)으로 실행하는 것이 가장 좋습니다.
# 여기서는 간단히 python main.py로 실행하겠습니다.
CMD ["python", "main.py"]