# CSV Plot GUI

이 저장소는 `csv_plot_gui.py` 기반의 간단한 CSV 그래프 생성 GUI 도구입니다. 로컬에서 CSV 파일을 열어 특정 컬럼을 선택하고 플롯을 생성할 수 있습니다. 또한 PyInstaller를 이용해 exe로 패키징한 빌드 스크립트 예시가 포함되어 있습니다.

핵심 파일
- `csv_plot_gui.py` — 메인 GUI 스크립트
- `plot_csv.py` — CSV 처리/플롯 유틸리티(있는 경우)
- `requirements.txt` — 필요한 Python 패키지
- `sample_data.csv` — 예제 데이터

빠른 시작

1) 필요한 패키지 설치

```powershell
py -m pip install --user -r d:\YuYu\Imsi_game\requirements.txt
```

2) 스크립트 실행

```powershell
py d:\YuYu\Imsi_game\csv_plot_gui.py
```

빌드(선택)

PyInstaller로 exe로 패키징하려면 PyInstaller 설치 후 아래 예시처럼 실행하세요.

```powershell
py -m pip install --user pyinstaller
py -m PyInstaller --name CSVPlotGUI --onefile --windowed --distpath "d:\YuYu\Imsi_game\dist_csv_gui" --workpath "d:\YuYu\Imsi_game\build_csv_gui" --specpath "d:\YuYu\Imsi_game" "d:\YuYu\Imsi_game\csv_plot_gui.py"
```

추가 설명과 사용법은 기존 `README_csv_gui.md` 파일을 참고하세요.

원격 리포지토리: https://github.com/artarnis-del/watchmans
