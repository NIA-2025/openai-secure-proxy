import os
from flask import Flask, request, jsonify
from google.cloud import secretmanager
from openai import OpenAI
import json

# ----------------------------------------------
# 1. 전역 변수 설정 (Secret Manager 정보를 환경 변수에서 로드)
# ----------------------------------------------
# SECRET_RESOURCE_PATH는 Cloud Run 배포 시 환경 변수로 직접 주입해야 합니다.
SECRET_RESOURCE_PATH = os.environ.get("SECRET_PATH_RESOURCE")

# ----------------------------------------------
# 2. Secret Manager에서 API 키를 가져오는 함수
# ----------------------------------------------
def get_secret_value(resource_path):
    """지정된 Secret Manager 비밀 값을 가져옵니다."""
    client = secretmanager.SecretManagerServiceClient()
    
    # Secret의 전체 리소스 경로를 사용하여 API 호출
    try:
        # Secret Manager API 호출
        response = client.access_secret_version(request={"name": resource_path})
        # 비밀 값 반환 (바이트를 문자열로 디코딩)
        return response.payload.data.decode("UTF-8")
    except Exception as e:
        # Secret Manager 접근 실패 시 로그를 상세히 남김
        print(f"Secret Manager에서 Secret을 가져오는 데 실패했습니다: {e}")
        # 키를 가져올 수 없으면 서버를 시작하지 않도록 오류 발생
        raise RuntimeError(f"OpenAI API 키를 로드할 수 없습니다. 경로: {resource_path}. 권한 및 Secret 이름을 확인하세요.")

# ----------------------------------------------
# 3. 애플리케이션 초기화 및 키 로드
# ----------------------------------------------
try:
    if not SECRET_RESOURCE_PATH:
        # SECRET_PATH_RESOURCE 환경 변수가 설정되지 않았다면 명시적 오류 발생
        raise RuntimeError("SECRET_PATH_RESOURCE 환경 변수가 설정되지 않았습니다. Cloud Run 설정을 확인하세요.")
        
    # 1. 서버 시작 시 Secret Manager에서 키를 로드
    OPENAI_API_KEY = get_secret_value(SECRET_RESOURCE_PATH)
    
    # 2. 로드된 키로 OpenAI 클라이언트 초기화
    openai_client = OpenAI(api_key=OPENAI_API_KEY)
    
except RuntimeError as e:
    # 키 로드 실패 시 서버 강제 종료 (보안상 매우 중요)
    print(f"FATAL ERROR: {e}")
    # Cloud Run Health Check 실패를 유도하여 컨테이너가 배포되지 않도록 함
    exit(1) 

# Flask 웹 애플리케이션 인스턴스 생성
app = Flask(__name__)

# ----------------------------------------------
# 4. 백엔드 서비스의 API 엔드포인트 (채팅 통신)
# ----------------------------------------------
@app.route("/chat", methods=["POST"])
def chat_endpoint():
    try:
        data = request.get_json()
        user_prompt = data.get("prompt")

        if not user_prompt:
            return jsonify({"error": "프롬프트가 필요합니다."}), 400

        # TODO: (다음 단계에서 구현) 여기에 DB 저장, 입력/출력 제한 로직 추가

        # OpenAI API 호출
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",  # 테스트를 위한 모델
            messages=[
                {"role": "system", "content": "당신은 사용자에게 친절하게 응답하는 AI 비서입니다."},
                {"role": "user", "content": user_prompt}
            ]
        )
        
        # 응답 추출 및 반환
        return jsonify({
            "response": response.choices[0].message.content
        })

    except Exception as e:
        print(f"API 처리 중 오류 발생: {e}")
        return jsonify({"error": "내부 서버 오류가 발생했습니다."}), 500

# ----------------------------------------------
# 5. 서버 실행 (Cloud Run 환경 설정)
# ----------------------------------------------
if __name__ == "__main__":
    # Cloud Run은 PORT 환경 변수를 사용합니다.
    port = int(os.environ.get("PORT", 8080))
    app.run(debug=False, host="0.0.0.0", port=port)