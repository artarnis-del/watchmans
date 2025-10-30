"""
plot_csv.py
간단한 CLI 유틸리티: CSV 파일의 시간열과 값열을 읽어 시간-값 그래프를 그립니다.
사용법 예:
    py plot_csv.py --file sample_data.csv --time-col time --value-col value --output sample_plot.png

기능:
- pandas로 CSV 읽기 (시간 열 자동 파싱)
- matplotlib로 그래프 생성 및 PNG로 저장(또는 화면에 표시)
- 기본적으로 첫 두 열을 시간/값으로 간주
"""
import argparse
import sys
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


def parse_args():
    p = argparse.ArgumentParser(description='CSV 시간-값 그래프 생성기')
    p.add_argument('--file', '-f', required=True, help='입력 CSV 파일 경로')
    p.add_argument('--time-col', default=None, help="시간 열 이름(기본: 첫 번째 열)")
    p.add_argument('--value-col', default=None, help="값 열 이름(기본: 두 번째 열)")
    p.add_argument('--output', '-o', default=None, help='출력 이미지 파일(.png). 지정하지 않으면 화면에 표시')
    p.add_argument('--fmt', default=None, help='시간 형식(format) (optional) — pandas.to_datetime의 format 인자')
    p.add_argument('--sep', default=None, help='CSV 구분자(예: "," 또는 "\t"). 자동 감지하면 비워둠')
    p.add_argument('--title', default='Time vs Value', help='그래프 제목')
    return p.parse_args()


def read_csv(file: Path, time_col: str | None, value_col: str | None, fmt: str | None, sep: str | None) -> pd.DataFrame:
    if not file.exists():
        raise FileNotFoundError(f"파일을 찾을 수 없습니다: {file}")

    # 판다스로 읽기; 구분자 자동 감지(문제 있으면 --sep 지정)
    read_kwargs = {}
    if sep:
        read_kwargs['sep'] = sep

    df = pd.read_csv(file, **read_kwargs)
    if df.shape[1] < 2:
        raise ValueError('CSV는 최소 두 개의 열(시간, 값)을 포함해야 합니다.')

    # 기본 컬럼 선택: 첫 번째, 두 번째
    if time_col is None:
        time_col = df.columns[0]
    if value_col is None:
        # 두 번째 열을 값으로 사용
        value_col = df.columns[1]

    if time_col not in df.columns:
        raise KeyError(f"시간 열 '{time_col}'이(가) CSV에 없습니다. 사용 가능한 열: {list(df.columns)}")
    if value_col not in df.columns:
        raise KeyError(f"값 열 '{value_col}'이(가) CSV에 없습니다. 사용 가능한 열: {list(df.columns)}")

    # 시간 열을 datetime으로 변환
    try:
        df[time_col] = pd.to_datetime(df[time_col], format=fmt, errors='raise', infer_datetime_format=(fmt is None))
    except Exception as e:
        # 실패하면 한 번 더 시도: errors='coerce'로 변환하여 NaT 확인
        df[time_col] = pd.to_datetime(df[time_col], format=fmt, errors='coerce', infer_datetime_format=(fmt is None))
        if df[time_col].isna().all():
            raise ValueError(f"시간 열을 datetime으로 파싱하지 못했습니다. (format={fmt}) 원본 샘플: {df.iloc[:3,0].tolist()}\n오류: {e}")

    # 값 열 숫자 변환
    try:
        df[value_col] = pd.to_numeric(df[value_col], errors='coerce')
    except Exception:
        raise ValueError('값 열을 숫자로 변환할 수 없습니다.')

    # Drop rows where time or value is NaN
    df = df.dropna(subset=[time_col, value_col])

    # 정렬
    df = df.sort_values(by=time_col)
    df = df.reset_index(drop=True)
    return df[[time_col, value_col]]


def plot_df(df: pd.DataFrame, time_col: str, value_col: str, title: str, output: Path | None):
    plt.figure(figsize=(10, 4))
    plt.plot(df[time_col], df[value_col], marker='o', linestyle='-')
    plt.xlabel('Time')
    plt.ylabel(value_col)
    plt.title(title)
    plt.grid(True)
    plt.tight_layout()

    if output:
        plt.savefig(output)
        print(f'그래프를 저장했습니다: {output}')
    else:
        plt.show()


def main():
    args = parse_args()
    file = Path(args.file)
    try:
        df = read_csv(file, args.time_col, args.value_col, args.fmt, args.sep)
    except Exception as e:
        print('파일 읽기/파싱 중 오류:', e, file=sys.stderr)
        sys.exit(1)

    time_col = args.time_col or df.columns[0]
    value_col = args.value_col or df.columns[1]

    output = Path(args.output) if args.output else None

    plot_df(df, time_col, value_col, args.title, output)


if __name__ == '__main__':
    main()
