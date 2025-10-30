CSV 시간-값 그래프 툴

사용법(간단):

1) 필요한 패키지 설치 (한 번만):

```powershell
py -m pip install --user pandas matplotlib
```

2) 샘플 실행(이미 예제 CSV가 포함되어 있습니다):

```powershell
py d:\YuYu\Imsi_game\plot_csv.py --file d:\YuYu\Imsi_game\sample_data.csv --output d:\YuYu\Imsi_game\sample_plot.png
```

3) 출력: `sample_plot.png` 파일이 생성됩니다. 지정하지 않으면 화면에 그래프가 표시됩니다.

옵션 요약:
- --time-col: 시간 열 이름(기본: 첫 열)
- --value-col: 값 열 이름(기본: 두 번째 열)
- --fmt: 시간 형식(예: "%Y-%m-%d %H:%M:%S")
- --sep: 구분자 지정(예: '\t')
- --output: 출력 PNG 파일 경로(지정하지 않으면 화면 표시)

문제 발생 시: CSV의 첫 5행을 붙여서 알려주시면 어떤 형식인지 보고 도와드리겠습니다.
