CSV GUI 플로터 사용법

필요 패키지 설치:
```powershell
py -m pip install --user -r d:\YuYu\Imsi_game\requirements.txt
```

실행 (스크립트 버전):
```powershell
py d:\YuYu\Imsi_game\csv_plot_gui.py
```

실행 (이미지로 저장 안하고 GUI로 사용): 파일 열기 -> (헤더 줄 번호가 기본 1이므로 필요하면 수정) -> 컬럼 선택 -> 플롯 -> 저장(원하면)

헤더가 위쪽에 길게 붙어 있는 CSV 처리 방법:
- CSV 파일 상단에 메타 정보(몇 줄)가 있고 실제 컬럼명이 예를 들어 6번째 줄에 있으면, GUI에서 '헤더 줄 번호(1-based)'에 `6` 을 입력하세요.
- 만약 컬럼명은 6번째 줄이지만 실제 데이터는 8번째 줄부터 시작하면, '데이터 시작 줄(1-based)'에 `8` 을 입력하세요. 그러면 GUI는 6번째 줄을 헤더로 사용하고, 8번째 줄을 데이터의 첫 행으로 사용합니다.
- 그러면 GUI가 처음 5줄을 건너뛰고 6번째 줄을 헤더로 사용하여 이후 데이터를 올바르게 읽습니다.

exe로 패키징 (선택)
- PyInstaller가 필요합니다. 설치:
```powershell
py -m pip install --user pyinstaller
```
- 빌드 예제:
```powershell
py -m PyInstaller --name CSVPlotGUI --onefile --windowed --distpath "d:\YuYu\Imsi_game\dist_csv_gui" --workpath "d:\YuYu\Imsi_game\build_csv_gui" --specpath "d:\YuYu\Imsi_game" "d:\YuYu\Imsi_game\csv_plot_gui.py"
```
- 빌드가 끝나면 `d:\YuYu\Imsi_game\dist_csv_gui\CSVPlotGUI.exe`가 생성됩니다.

문제가 발생하면 전체 빌드 로그(오류 포함)를 붙여 주세요. 제가 도와드리겠습니다.
