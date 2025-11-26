# Changelog

모든 프로젝트 변경 사항은 이 파일에 기록됩니다.

## [1.2.0] - 2025-11-26
### Added
- **Browser Mode**: Selenium을 이용한 브라우저 기반 추출 기능 추가.
- **Recursive Download**: 하위 페이지 재귀 다운로드 기능 추가.
- **Content Filtering**: 불필요한 메뉴(PDF, HTML 등) 제거 기능 추가.

### Changed
- GUI가 브라우저 제어 방식으로 전면 개편됨.
- `requirements.txt`에 `selenium`, `webdriver-manager`, `beautifulsoup4` 추가.

## [1.1.0] - 2025-11-26
### Added
- **GUI**: Tkinter 기반의 그래픽 사용자 인터페이스 추가.
- **Authentication**: ID/Password 및 API Key 로그인 지원.
- **Project Selection**: 프로젝트 목록 조회 및 선택 기능.
- **Page Selection**: 위키 페이지 개별 선택 기능.

## [1.0.0] - 2025-11-26
### Added
- **CLI**: `wiki_extractor.py` 초기 버전.
- Redmine API를 이용한 위키 페이지 다운로드.
- Textile -> Markdown 변환 지원.
