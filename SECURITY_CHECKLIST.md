# 공개 전 보안 체크리스트

이 저장소는 포트폴리오 공개를 전제로 만든 샘플입니다. 실제 운영 코드, 사내 네트워크 정보, 작업자 개인정보, 설비 파일을 포함하지 마세요.

## 1. 코드 확인

- [ ] 실명, 사번, 연락처, 이메일 주소가 남아 있지 않은가?
- [ ] 조직명, 회사명, 고객사명, 공장명, 라인명, 설비명이 남아 있지 않은가?
- [ ] 내부 IP, 내부 포트, 운영 엔드포인트, 사내 서버명이 남아 있지 않은가?
- [ ] API Key, Token, Password, 인증서 경로가 하드코딩되어 있지 않은가?
- [ ] 프롬프트, 주석, 예시 문장에 실제 업무 정보가 남아 있지 않은가?

## 2. 파일 확인

- [ ] `.env` 파일을 제외했는가?
- [ ] 원본 엑셀, CSV, 로그, 캡처 이미지, 녹음 파일을 제외했는가?
- [ ] LabVIEW 원본 VI, CTL, 프로젝트 파일을 제외했는가?
- [ ] 빌드 산출물, 캐시, `__pycache__`를 제외했는가?

## 3. Git 이력 확인

민감 정보가 한 번이라도 commit에 들어갔다면 단순 삭제 commit만으로는 부족합니다. 가장 안전한 방식은 **공개용 폴더를 새로 만들고, 그 폴더에서 새 repository를 시작하는 것**입니다.

```bash
git init -b main
git add .
git commit -m "Add public local LLM field monitoring agent sample"
```

## 4. 검색 명령 예시

Linux/macOS:

```bash
grep -R -n -E "실제이름|회사명|고객사명|공장명|내부IP|password|token|secret|api_key" .
```

Windows PowerShell:

```powershell
Select-String -Path .\* -Pattern "실제이름|회사명|고객사명|공장명|내부IP|password|token|secret|api_key" -Recurse
```
