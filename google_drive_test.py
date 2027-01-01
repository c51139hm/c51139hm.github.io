import os
import json
import io
from datetime import datetime, timezone

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload

# =====================================
# GitHub Secretsから認証情報取得
# =====================================

TOKEN_JSON = os.environ["GOOGLE_TOKEN_JSON"]
FOLDER_ID = os.environ["GOOGLE_FOLDER_ID"]

SCOPES = [
    "https://www.googleapis.com/auth/drive.file"
]

# =====================================
# Google認証
# =====================================

credentials = Credentials.from_authorized_user_info(
    json.loads(TOKEN_JSON),
    SCOPES
)

if not credentials.valid:

    if credentials.refresh_token:
        credentials.refresh(Request())
    else:
        raise RuntimeError("Google更新トークンがありません")

print("Google認証成功")

# =====================================
# Google Drive API接続
# =====================================

service = build(
    "drive",
    "v3",
    credentials=credentials
)

# =====================================
# テストCSV作成
# =====================================

now = datetime.now(
    timezone.utc
).strftime("%Y-%m-%d %H:%M:%S UTC")

csv_content = (
    "項目,値\n"
    f"GitHub Actions接続確認,{now}\n"
)

csv_bytes = csv_content.encode("utf-8-sig")

media = MediaIoBaseUpload(
    io.BytesIO(csv_bytes),
    mimetype="text/csv",
    resumable=False
)

# =====================================
# Google Driveへアップロード
# =====================================

metadata = {
    "name": "GitHubActions接続確認.csv",
    "parents": [FOLDER_ID]
}

result = service.files().create(
    body=metadata,
    media_body=media,
    fields="id,name"
).execute()

print("アップロード成功")
print("ファイル名 =", result["name"])
print("GitHub Actions Google Drive接続テスト成功")
