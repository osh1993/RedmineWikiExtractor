# Redmine Wiki Extractor

이 스크립트는 Redmine 프로젝트에서 Wiki 페이지를 다운로드하여 Markdown 파일로 저장합니다.

## 설치 (Installation)

1.  필요한 Python 패키지를 설치합니다:
    ```bash
    pip install -r requirements.txt
    ```

## 사용법 (Usage)

Redmine URL, API Key, 프로젝트 식별자(Identifier)를 사용하여 스크립트를 실행합니다.

```bash
python wiki_extractor.py --url "https://redmine.example.com" --key "YOUR_API_KEY" --project "project-identifier"
```

### 인자 (Arguments)

-   `--url`: Redmine 인스턴스의 URL (예: `https://redmine.example.com`).
-   `--key`: Redmine API Key (Redmine의 "내 계정"에서 확인 가능).
-   `--project`: Wiki를 다운로드할 프로젝트의 식별자 또는 ID.
-   `--output`: (선택 사항) 파일을 저장할 디렉토리. 기본값은 `output`입니다.
-   `--convert-textile`: (선택 사항) Redmine Wiki가 Textile 형식을 사용하고 있어 Markdown으로 변환하려는 경우 이 플래그를 사용합니다.

### 예시 (Example)

`my-project` 프로젝트에서 위키 페이지를 다운로드하여 `docs` 폴더에 저장하고, Textile 형식을 변환하는 예시:

```bash
python wiki_extractor.py --url "https://redmine.mycompany.com" --key "a1b2c3d4e5" --project "my-project" --output "docs" --convert-textile
```

## GUI 사용법 (GUI Usage)

# Redmine Wiki Extractor

이 스크립트는 Redmine 프로젝트에서 Wiki 페이지를 다운로드하여 Markdown 파일로 저장합니다.

## 설치 (Installation)

1.  필요한 Python 패키지를 설치합니다:
    ```bash
    pip install -r requirements.txt
    ```

## 사용법 (Usage)

Redmine URL, API Key, 프로젝트 식별자(Identifier)를 사용하여 스크립트를 실행합니다.

```bash
python wiki_extractor.py --url "https://redmine.example.com" --key "YOUR_API_KEY" --project "project-identifier"
```

### 인자 (Arguments)

-   `--url`: Redmine 인스턴스의 URL (예: `https://redmine.example.com`).
-   `--key`: Redmine API Key (Redmine의 "내 계정"에서 확인 가능).
-   `--project`: Wiki를 다운로드할 프로젝트의 식별자 또는 ID.
-   `--output`: (선택 사항) 파일을 저장할 디렉토리. 기본값은 `output`입니다.
-   `--convert-textile`: (선택 사항) Redmine Wiki가 Textile 형식을 사용하고 있어 Markdown으로 변환하려는 경우 이 플래그를 사용합니다.

### 예시 (Example)

`my-project` 프로젝트에서 위키 페이지를 다운로드하여 `docs` 폴더에 저장하고, Textile 형식을 변환하는 예시:

```bash
python wiki_extractor.py --url "https://redmine.mycompany.com" --key "a1b2c3d4e5" --project "my-project" --output "docs" --convert-textile
```

## GUI 사용법 (GUI Usage)

명령줄 인터페이스(CLI)가 익숙하지 않다면 GUI를 사용할 수 있습니다.

1.  다음 명령어로 GUI를 실행합니다:
    ```bash
    python wiki_extractor_gui.py
    ```
2.  **Browser Mode** 창이 뜹니다.
3.  "Launch Browser" 버튼을 클릭하여 크롬/엣지 브라우저를 엽니다.
4.  브라우저에서 Redmine에 로그인하고, 다운로드하려는 위키 페이지로 이동합니다.
5.  **현재 페이지만 다운로드**: "Download Current Page" 버튼을 클릭합니다.
6.  **연결된 모든 페이지 다운로드**: "Download All Linked Pages" 버튼을 클릭합니다 (현재 페이지에 링크된 모든 위키 페이지를 순회하며 다운로드).
7.  다운로드된 파일은 `output` 폴더에 저장됩니다.
