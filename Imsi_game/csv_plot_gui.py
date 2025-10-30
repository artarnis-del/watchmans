import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path
import pandas as pd
import matplotlib
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import matplotlib.pyplot as plt
import csv
import json
from datetime import datetime

matplotlib.use('TkAgg')


class CSVPlotGUI:
    def __init__(self, master):
        self.master = master
        master.title('CSV Time-Value Plotter')
        master.geometry('920x640')

        # Top frame: file controls
        top = ttk.Frame(master, padding=8)
        top.pack(side='top', fill='x')

        self.file_label = ttk.Label(top, text='파일: (없음)')
        self.file_label.pack(side='left')

        ttk.Button(top, text='열기', command=self.open_file).pack(side='left', padx=6)
        ttk.Button(top, text='저장 (PNG)', command=self.save_png).pack(side='left')
        ttk.Button(top, text='메모 내보내기', command=self.export_notes).pack(side='left', padx=6)

        # Options frame
        opts = ttk.Frame(master, padding=8)
        opts.pack(side='top', fill='x')

        ttk.Label(opts, text='시간 열:').grid(row=0, column=0, sticky='w')
        # initially disabled until user selects header/data row
        self.time_col_cb = ttk.Combobox(opts, state='disabled', values=[])
        self.time_col_cb.grid(row=0, column=1, sticky='w', padx=6)

        ttk.Label(opts, text='값 열:').grid(row=0, column=2, sticky='w')
        # initially disabled until user selects header/data row
        self.value_col_cb = ttk.Combobox(opts, state='disabled', values=[])
        self.value_col_cb.grid(row=0, column=3, sticky='w', padx=6)

        ttk.Label(opts, text='시간 포맷(선택):').grid(row=1, column=0, sticky='w', pady=6)
        self.fmt_entry = ttk.Entry(opts)
        self.fmt_entry.grid(row=1, column=1, sticky='w')

        # 헤더 줄 번호 (1-based): CSV의 실제 헤더가 있는 줄 번호를 입력하세요.
        # 예: 파일 상단에 메타데이터가 5줄 있고 6번째 줄이 헤더면 6을 입력하세요.
        ttk.Label(opts, text='헤더 줄 번호(1-based):').grid(row=1, column=2, sticky='w')
        self.header_line_entry = ttk.Entry(opts, width=6)
        self.header_line_entry.insert(0, '1')
        self.header_line_entry.grid(row=1, column=3, sticky='w')

        # 데이터 시작 줄 (1-based, optional): 실제 값 행이 시작되는 줄 번호를 입력할 수 있습니다.
        ttk.Label(opts, text='데이터 시작 줄(1-based, 옵션):').grid(row=2, column=0, sticky='w', pady=6)
        self.data_start_entry = ttk.Entry(opts, width=6)
        self.data_start_entry.grid(row=2, column=1, sticky='w')

        # Allow user to pick any row to *use as header labels* (1-based). This will populate
        # the time/value comboboxes with the values from that row so the user can select them.
        ttk.Label(opts, text='헤더용 행 선택(1-based):').grid(row=2, column=2, sticky='w')
        self.header_row_cb = ttk.Combobox(opts, state='readonly', values=[], width=6)
        self.header_row_cb.grid(row=2, column=3, sticky='w')
        ttk.Button(opts, text='행 적용', command=self.apply_header_row).grid(row=2, column=5, padx=6)

        self.sep_entry = ttk.Entry(opts, width=6)
        self.sep_entry.grid(row=3, column=3, sticky='w')
        ttk.Label(opts, text='구분자 (선택, 기본 자동감지)').grid(row=3, column=2, sticky='w')

        # Style selection
        ttk.Label(opts, text='스타일:').grid(row=0, column=4, padx=(20, 6))
        self.style_cb = ttk.Combobox(opts, state='readonly', values=['seaborn-v0_8', 'ggplot', 'fivethirtyeight', 'classic'])
        self.style_cb.set('seaborn-v0_8')
        self.style_cb.grid(row=0, column=5)

        # Plot button is disabled until header row is applied
        self.plot_btn = ttk.Button(opts, text='플롯', command=self.plot)
        self.plot_btn.grid(row=1, column=5, padx=8)
        self.plot_btn.config(state='disabled')

        # Preview area (shows first few raw rows so user can confirm delimiter/columns)
        preview_frame = ttk.LabelFrame(master, text='미리보기 (원시 데이터 첫 10행)')
        preview_frame.pack(side='top', fill='x', padx=8, pady=(4, 8))
        self.preview_text = scrolledtext.ScrolledText(preview_frame, height=6, wrap='none')
        self.preview_text.pack(side='top', fill='x')

        # Figure area
        self.fig, self.ax = plt.subplots(figsize=(9, 5))
        self.canvas = FigureCanvasTkAgg(self.fig, master)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(side='top', fill='both', expand=1)

        # Navigation toolbar
        toolbar = NavigationToolbar2Tk(self.canvas, master)
        toolbar.update()
        self.canvas._tkcanvas.pack(side='top', fill='both', expand=1)

        # Status
        self.status = ttk.Label(master, text='준비', relief='sunken', anchor='w')
        self.status.pack(side='bottom', fill='x')

        # internal
        self.current_file = None
        self.df = None
        # interactive notes: map index -> {'text': str, 'offset': (dx,dy)}
        self.notes = {}
        # map index -> annotation artist
        self.note_artists = {}
        # currently selected note index (for deletion via Del)
        self._selected_note = None
        # persistent notes file (per-project)
        try:
            self._notes_path = Path(__file__).parent / 'csv_plot_notes.json'
        except Exception:
            self._notes_path = Path('csv_plot_notes.json')
        self.persistent_notes = []
        self._load_persistent_notes()

    def set_status(self, text: str):
        self.status.config(text=text)

    def _load_persistent_notes(self):
        try:
            if self._notes_path.exists():
                with open(self._notes_path, 'r', encoding='utf-8') as fh:
                    self.persistent_notes = json.load(fh)
            else:
                self.persistent_notes = []
        except Exception:
            self.persistent_notes = []

    def _save_persistent_notes(self):
        try:
            with open(self._notes_path, 'w', encoding='utf-8') as fh:
                json.dump(self.persistent_notes, fh, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _restore_persistent_notes_for_current_file(self):
        """Restore persistent notes that match the currently opened file by time (approx match)."""
        if not self.current_file or getattr(self, 'last_plot_df', None) is None:
            return
        try:
            times = pd.to_datetime(self.last_plot_df[self._last_time_col], errors='coerce')
        except Exception:
            try:
                times = pd.to_datetime(self.last_plot_df[self._last_time_col].astype(str), errors='coerce')
            except Exception:
                return

        for pn in list(self.persistent_notes):
            try:
                if pn.get('file') != str(self.current_file):
                    continue
                pn_time = pd.to_datetime(pn.get('time'), errors='coerce')
                if pd.isna(pn_time):
                    continue
                # find nearest time index
                diffs = (times - pn_time).abs()
                if diffs.isna().all():
                    continue
                best = int(diffs.idxmin())
                # allow reasonable tolerance (e.g., 1 day) but accept small differences
                if diffs.iloc[best] > pd.Timedelta(seconds=1):
                    # still accept — many CSVs have string times; user can verify
                    pass
                row = self.last_plot_df.loc[best]
                offset = tuple(pn.get('offset', (0, 0)))
                text = pn.get('text', '')
                arrowprops = dict(arrowstyle='->') if offset != (0, 0) else None
                ann = self.ax.annotate(text, xy=(row[self._last_time_col], row[self._last_value_col]), xytext=offset, textcoords='offset points', picker=5,
                                       arrowprops=arrowprops, bbox=dict(boxstyle='round', fc='w', alpha=0.8), fontsize=8)
                self.note_artists[best] = ann
                self.notes[best] = {'text': text, 'offset': offset}
            except Exception:
                continue
        try:
            self.canvas.draw()
        except Exception:
            pass

    def open_file(self):
        path = filedialog.askopenfilename(title='CSV 파일 선택', filetypes=[('CSV files', '*.csv'), ('All files', '*.*')])
        if not path:
            return
        self.current_file = Path(path)
        self.file_label.config(text=f'파일: {self.current_file.name}')
        self.set_status('파일 로딩 중...')
        # Robust CSV read: read without header first, then apply user-specified header/data-start.
        sep = self.sep_entry.get() or None
        header_line = getattr(self, 'header_line_entry', None)
        header_val = header_line.get().strip() if header_line is not None else ''
        data_start_entry = getattr(self, 'data_start_entry', None)
        data_start_val = data_start_entry.get().strip() if data_start_entry is not None else ''

        # Detect encoding by trial (utf-8 -> cp949 -> latin1) and sniff delimiter from several sample lines
        def _detect_encoding(path):
            for enc in ('utf-8', 'cp949', 'latin1'):
                try:
                    with open(path, 'r', encoding=enc) as fh:
                        fh.read(2048)
                    return enc
                except Exception:
                    continue
            return 'utf-8'

        def _sniff_delim(sample_text):
            # Try csv.Sniffer on multiple lines first
            try:
                sniff = csv.Sniffer()
                s = '\n'.join([ln for ln in sample_text.splitlines() if ln.strip()][:20])
                if s:
                    return sniff.sniff(s).delimiter
            except Exception:
                pass
            # Fallback: choose the delimiter that appears most often in the first non-empty line
            first = next((ln for ln in sample_text.splitlines() if ln.strip()), '')
            candidates = [',', '\t', ';', '|']
            best = max(candidates, key=lambda d: first.count(d)) if first else ','
            return best

        encoding = _detect_encoding(self.current_file)
        # read a sample for delimiter sniffing
        try:
            with open(self.current_file, 'r', encoding=encoding, errors='replace') as fh:
                sample_text = ''.join([next(fh) for _ in range(100)])
        except StopIteration:
            # file shorter than 100 lines; read whole file
            with open(self.current_file, 'r', encoding=encoding, errors='replace') as fh:
                sample_text = fh.read()
        except Exception:
            sample_text = ''

        if sep:
            delim = sep
        else:
            delim = _sniff_delim(sample_text or '')

        read_kwargs = {'low_memory': False, 'header': None, 'engine': 'python', 'encoding': encoding}
        read_kwargs['sep'] = delim

        try:
            raw = pd.read_csv(self.current_file, **read_kwargs)
        except Exception:
            # Fallback: parse with python csv.reader to tolerate irregular rows (use detected encoding/delim)
            try:
                rows = []
                with open(self.current_file, newline='') as fh:
                    # reopen with binary and decode per encoding to be robust
                    text = fh.read()
                # split using csv.reader from the detected delimiter
                for line in text.splitlines():
                    # Use csv.reader on each line to handle quoting
                    rdr = csv.reader([line], delimiter=delim)
                    for r in rdr:
                        rows.append([c for c in r])

                if not rows:
                    raise ValueError('CSV 파일에 행이 없습니다.')

                max_cols = max(len(r) for r in rows)
                # normalize rows to max_cols by padding with empty strings
                norm = [r + [''] * (max_cols - len(r)) for r in rows]
                raw = pd.DataFrame(norm)
            except Exception as e2:
                self.set_status('파일 읽기 실패')
                messagebox.showerror('읽기 오류', f'CSV를 읽는 중 오류가 발생했습니다:\n{e2}')
                return

        # populate preview area to let user confirm column splitting
        try:
            preview_str = raw.head(10).to_string(index=False)
            self.preview_text.config(state='normal')
            self.preview_text.delete('1.0', tk.END)
            self.preview_text.insert(tk.END, preview_str)
            self.preview_text.config(state='disabled')
        except Exception:
            pass

        # Determine header index (0-based) and data start index (0-based)
        if header_val and header_val.isdigit():
            header_idx = max(1, int(header_val)) - 1
        else:
            header_idx = 0

        if data_start_val and data_start_val.isdigit():
            data_start_idx = max(1, int(data_start_val)) - 1
        else:
            data_start_idx = header_idx + 1

        # Clamp indices
        n_rows = len(raw)
        if header_idx >= n_rows:
            header_idx = 0
        if data_start_idx >= n_rows:
            data_start_idx = min(header_idx + 1, n_rows)

        # Extract header row (as strings)
        try:
            cols = raw.iloc[header_idx].astype(str).tolist()
        except Exception:
            cols = [f'col{i}' for i in range(raw.shape[1])]

        # Extract data rows
        try:
            df = raw.iloc[data_start_idx:].reset_index(drop=True)
            # Assign column names (truncate or extend as needed)
            if df.shape[1] >= len(cols):
                df.columns = cols + [f'col{i}' for i in range(len(cols), df.shape[1])]
            else:
                # fewer columns in data than header; pad header names
                padded = cols[:df.shape[1]]
                df.columns = padded
        except Exception as e:
            self.set_status('파일 변환 실패')
            messagebox.showerror('처리 오류', f'CSV 처리 중 오류가 발생했습니다:\n{e}')
            return

            # If user provided a data start line, trim rows before the data start.
            data_start_entry = getattr(self, 'data_start_entry', None)
            data_start_val = data_start_entry.get().strip() if data_start_entry is not None else ''
            # header line numeric value (if provided) or default to 1
            h = int(header_val) if (header_val and header_val.isdigit()) else 1
            if data_start_val and data_start_val.isdigit():
                d = max(1, int(data_start_val))
                offset = d - h
                if offset > 0:
                    df = df.iloc[offset:].reset_index(drop=True)

        if df.shape[1] < 2:
            messagebox.showerror('형식 오류', 'CSV는 최소 두 개의 열(시간, 값)을 포함해야 합니다.')
            self.set_status('열 부족')
            return

        # store raw and df, and let the user pick which row to use as header labels
        self.raw = raw
        self.df = df

        # populate header-row selector (1-based indices)
        max_preview = min(200, n_rows)
        self.header_row_cb['values'] = [str(i) for i in range(1, max_preview + 1)]
        # set default selection to header_idx+1
        try:
            default_sel = str(header_idx + 1)
        except Exception:
            default_sel = '1'
        self.header_row_cb.set(default_sel)
        # apply selected header row to set column names and populate comboboxes
        self.apply_header_row()
        # restore any persistent notes for this file (after header applied)
        try:
            self._restore_persistent_notes_for_current_file()
        except Exception:
            pass
        self.set_status(f'파일 로드 완료: {len(df)} 행 (헤더 행: {self.header_row_cb.get()})')

    def plot(self):
        if self.df is None:
            messagebox.showinfo('알림', '먼저 CSV 파일을 불러오세요.')
            return
        time_col = self.time_col_cb.get()
        value_col = self.value_col_cb.get()
        fmt = self.fmt_entry.get() or None
        style = self.style_cb.get() or 'seaborn-v0_8'

        if not time_col or not value_col:
            messagebox.showinfo('알림', '시간 열과 값 열을 선택하세요.')
            return

        df = self.df.copy()
        try:
            df[time_col] = pd.to_datetime(df[time_col], format=fmt, errors='coerce', infer_datetime_format=(fmt is None))
        except Exception:
            df[time_col] = pd.to_datetime(df[time_col], format=fmt, errors='coerce', infer_datetime_format=(fmt is None))

        if df[time_col].isna().all():
            messagebox.showerror('파싱 오류', '시간 열을 datetime으로 변환하지 못했습니다. format을 수동으로 지정해 보세요.')
            self.set_status('시간 파싱 실패')
            return

        df[value_col] = pd.to_numeric(df[value_col], errors='coerce')
        df = df.dropna(subset=[time_col, value_col])
        df = df.sort_values(by=time_col)

        # apply style
        plt.style.use(style)
        self.ax.clear()

        # plot with nicer formatting
        self.ax.plot(df[time_col], df[value_col], marker='o', linestyle='-', linewidth=1.5, markersize=4)
        self.ax.set_title(f'{self.current_file.name} — {value_col} over Time')
        self.ax.set_xlabel('Time')
        self.ax.set_ylabel(value_col)
        self.ax.grid(True, alpha=0.4)

        # nicer date formatting
        try:
            import matplotlib.dates as mdates
            # auto format based on range
            self.ax.xaxis.set_major_locator(mdates.AutoDateLocator())
            self.ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(mdates.AutoDateLocator()))
        except Exception:
            pass

        # store last plotted dataframe and columns for interactive click-notes
        try:
            import matplotlib.dates as mdates
            df['_mpl_time'] = mdates.date2num(df[time_col])
        except Exception:
            # fallback: convert datetime to numeric via astype
            try:
                df['_mpl_time'] = df[time_col].astype('int64') / 1e9
            except Exception:
                df['_mpl_time'] = np.arange(len(df))

        self.last_plot_df = df.reset_index(drop=True)
        self._last_time_col = time_col
        self._last_value_col = value_col

        # clear previous note annotations (support both dict and list legacy states)
        try:
            if isinstance(self.note_artists, dict):
                artists = list(self.note_artists.values())
            else:
                artists = list(self.note_artists or [])
            for artist in artists:
                try:
                    artist.remove()
                except Exception:
                    pass
        except Exception:
            pass
        # always use a dict mapping idx -> AnnotationArtist
        self.note_artists = {}

        # restore saved notes annotations (if any) for indices present in this dataframe
        try:
            for idx, meta in getattr(self, 'notes', {}).items():
                try:
                    if idx is None:
                        continue
                    if idx < 0 or idx >= len(self.last_plot_df):
                        continue
                    t = self.last_plot_df.loc[idx, time_col]
                    v = self.last_plot_df.loc[idx, value_col]
                    # support simple string notes or metadata dicts
                    if isinstance(meta, dict):
                        text = meta.get('text', '')
                        offset = meta.get('offset', (10, 10))
                    else:
                        text = str(meta)
                        offset = (10, 10)
                    arrowprops = dict(arrowstyle='->') if offset != (0, 0) else None
                    ann = self.ax.annotate(text, xy=(t, v), xytext=offset, textcoords='offset points', picker=5,
                                           arrowprops=arrowprops,
                                           bbox=dict(boxstyle='round', fc='w', alpha=0.8), fontsize=8)
                    self.note_artists[int(idx)] = ann
                except Exception:
                    continue
        except Exception:
            pass

        self.fig.tight_layout()
        self.canvas.draw()
        # bind click handler (once)
        try:
            self.canvas.mpl_connect('button_press_event', self.on_click)
            # also bind motion and release for dragging annotations
            self.canvas.mpl_connect('motion_notify_event', self._on_motion)
            self.canvas.mpl_connect('button_release_event', self._on_release)
            # bind key events for delete
            self.canvas.mpl_connect('key_press_event', self._on_key_press)
        except Exception:
            pass

        self.set_status(f'플롯 완료 — {len(df)} 포인트')

    def apply_header_row(self):
        """Apply the selected header row (1-based) from self.raw as column labels for self.df.
        This lets the user click the row that actually contains the labels (e.g. line 11).
        """
        if not hasattr(self, 'raw'):
            return
        sel = self.header_row_cb.get() if getattr(self, 'header_row_cb', None) is not None else ''
        if not sel or not sel.isdigit():
            return
        idx = max(1, int(sel)) - 1
        n_rows = len(self.raw)
        if idx < 0 or idx >= n_rows:
            return
        try:
            cols = self.raw.iloc[idx].astype(str).tolist()
        except Exception:
            cols = [f'col{i}' for i in range(self.raw.shape[1])]

        # apply to df (data rows already in self.df)
        if self.df is None:
            df = self.raw.copy()
        else:
            df = self.df

        # assign column names, padding or truncating as needed
        if df.shape[1] >= len(cols):
            df.columns = cols + [f'col{i}' for i in range(len(cols), df.shape[1])]
        else:
            df.columns = cols[:df.shape[1]]

        self.df = df
        cols_list = list(df.columns)
        self.time_col_cb['values'] = cols_list
        self.value_col_cb['values'] = cols_list
        # enable selectors and plot button now that header row is applied
        try:
            self.time_col_cb.config(state='readonly')
            self.value_col_cb.config(state='readonly')
        except Exception:
            pass
        try:
            self.plot_btn.config(state='normal')
        except Exception:
            pass
        if len(cols_list) >= 1:
            self.time_col_cb.set(cols_list[0])
        if len(cols_list) >= 2:
            self.value_col_cb.set(cols_list[1])
        self.set_status(f'헤더 행 {idx+1} 적용 — {len(df)} 행')

    # --- Interactive click-to-note feature -------------------------------------------------
    def on_click(self, event):
        # only respond to clicks inside the plot axes
        if event.inaxes is None or not hasattr(self, 'last_plot_df'):
            return
        if event.inaxes != self.ax:
            return

        # Left-click: if user clicked on an existing annotation, start dragging
        try:
            btn = int(getattr(event, 'button', 1))
        except Exception:
            btn = 1

        if btn == 1:
            # check for hit on any annotation; select and start dragging if hit
            for idx, ann in list(self.note_artists.items()):
                try:
                    hit, _ = ann.contains(event)
                except Exception:
                    hit = False
                if hit:
                    # mark as selected for potential deletion
                    try:
                        self._selected_note = int(idx)
                    except Exception:
                        self._selected_note = idx
                    # start dragging this annotation
                    self._dragging = {'idx': idx, 'ann': ann, 'press_event': event, 'start_offset': tuple(self.notes.get(idx, {}).get('offset', (0, 0)))}
                    return
            # clicked empty space -- clear selection
            self._selected_note = None
            return

        # Right-click: find nearest data point and open editor
        if btn == 3:
            x = event.xdata
            y = event.ydata
            idx = self._find_nearest_point(x, y)
            if idx is None:
                return
            try:
                row = self.last_plot_df.loc[idx]
            except Exception:
                return
            self._show_note_editor(int(idx), row)

    def _find_nearest_point(self, x, y, max_dist=0.03):
        """Find nearest point in last_plot_df to (x,y).
        max_dist is relative in normalized data units (fraction of range).
        Returns integer index in last_plot_df or None.
        """
        df = getattr(self, 'last_plot_df', None)
        if df is None or df.empty:
            return None
        xv = df.get('_mpl_time')
        yv = df.get(self._last_value_col)
        if xv is None or yv is None:
            return None
        xv = np.asarray(xv, dtype=float)
        yv = np.asarray(yv, dtype=float)
        # normalize distances
        xr = xv.max() - xv.min() if xv.max() != xv.min() else 1.0
        yr = yv.max() - yv.min() if yv.max() != yv.min() else 1.0
        dx = (xv - float(x)) / xr
        dy = (yv - float(y)) / yr
        dist = np.hypot(dx, dy)
        best = np.argmin(dist)
        if dist[best] <= max_dist:
            return int(best)
        return None

    def _on_motion(self, event):
        # handle dragging of an annotation if in progress
        drag = getattr(self, '_dragging', None)
        if not drag:
            return
        if event.inaxes is None:
            return
        try:
            press = drag['press_event']
            ann = drag['ann']
            idx = drag['idx']
            start_offset = drag.get('start_offset', (0, 0))
            # figure out pixel -> point conversion
            pts_per_pixel = 72.0 / self.fig.dpi
            dx_pixels = event.x - press.x
            dy_pixels = event.y - press.y
            dx_pts = dx_pixels * pts_per_pixel
            dy_pts = -dy_pixels * pts_per_pixel  # invert y
            new_offset = (start_offset[0] + dx_pts, start_offset[1] + dy_pts)
            # update annotation position
            try:
                ann.set_position(new_offset)
                # also set annotation.xyann if available
                try:
                    ann.xyann = new_offset
                except Exception:
                    pass
                # store temporarily (do not finalize until release)
                self.canvas.draw_idle()
            except Exception:
                pass
        except Exception:
            return

    def _on_release(self, event):
        drag = getattr(self, '_dragging', None)
        if not drag:
            return
        ann = drag['ann']
        idx = drag['idx']
        press = drag['press_event']
        start_offset = drag.get('start_offset', (0, 0))
        pts_per_pixel = 72.0 / self.fig.dpi
        dx_pixels = event.x - press.x
        dy_pixels = event.y - press.y
        dx_pts = dx_pixels * pts_per_pixel
        dy_pts = -dy_pixels * pts_per_pixel
        final_offset = (start_offset[0] + dx_pts, start_offset[1] + dy_pts)
        try:
            meta = self.notes.get(idx, {'text': '', 'offset': (0, 0)})
            meta['offset'] = (round(final_offset[0], 1), round(final_offset[1], 1))
            self.notes[idx] = meta
            # remove old artist
            old = self.note_artists.get(idx)
            if old is not None:
                try:
                    old.remove()
                except Exception:
                    pass
                self.note_artists.pop(idx, None)
            # recreate annotation with arrow if offset non-zero
            try:
                row = self.last_plot_df.loc[idx]
                t = row[self._last_time_col]
                v = row[self._last_value_col]
                offset = meta.get('offset', (0, 0))
                arrowprops = dict(arrowstyle='->') if offset != (0, 0) else None
                ann2 = self.ax.annotate(meta.get('text', ''), xy=(t, v), xytext=offset, textcoords='offset points', picker=5,
                                        arrowprops=arrowprops, bbox=dict(boxstyle='round', fc='w', alpha=0.8), fontsize=8)
                self.note_artists[idx] = ann2
                # persist the change
                if self.current_file is not None:
                    try:
                        try:
                            t_iso = pd.to_datetime(row[self._last_time_col]).isoformat()
                        except Exception:
                            t_iso = str(row[self._last_time_col])
                        self.persistent_notes = [pn for pn in self.persistent_notes if not (pn.get('file') == str(self.current_file) and pn.get('time') == t_iso)]
                        self.persistent_notes.append({'file': str(self.current_file), 'time': t_iso, 'value': str(row[self._last_value_col]), 'offset': list(meta.get('offset', (0, 0))), 'text': meta.get('text', '')})
                        self._save_persistent_notes()
                    except Exception:
                        pass
            except Exception:
                pass
        except Exception:
            pass
        try:
            self.canvas.draw()
        except Exception:
            pass
        self._dragging = None
        # clear selection after finishing drag
        try:
            self._selected_note = None
        except Exception:
            pass

    def _on_key_press(self, event):
        """Handle key presses on the canvas. Press Delete to remove the selected note."""
        try:
            key = getattr(event, 'key', None)
        except Exception:
            key = None
        if not key:
            return
        # accept 'delete' or 'del' (matplotlib sends 'delete')
        if key.lower() in ('delete', 'del', 'backspace'):
            idx = getattr(self, '_selected_note', None)
            if idx is None:
                return
            try:
                self._delete_note(int(idx))
            except Exception:
                try:
                    self._delete_note(idx)
                except Exception:
                    pass

    def _delete_note(self, idx):
        """Remove a note annotation and its persistent entry for the current file.

        idx may be an integer index into last_plot_df.
        """
        # remove artist
        try:
            art = self.note_artists.get(idx)
            if art is not None:
                try:
                    art.remove()
                except Exception:
                    pass
                self.note_artists.pop(idx, None)
        except Exception:
            pass

        # remove in-memory note
        try:
            if idx in self.notes:
                self.notes.pop(idx, None)
        except Exception:
            pass

        # remove from persistent notes if matching this file/time
        try:
            if self.current_file is not None and getattr(self, 'last_plot_df', None) is not None:
                try:
                    row = self.last_plot_df.loc[int(idx)]
                    try:
                        t_iso = pd.to_datetime(row[self._last_time_col]).isoformat()
                    except Exception:
                        t_iso = str(row[self._last_time_col])
                    # filter out matching persistent entries
                    self.persistent_notes = [pn for pn in self.persistent_notes if not (pn.get('file') == str(self.current_file) and pn.get('time') == t_iso)]
                    self._save_persistent_notes()
                except Exception:
                    # fallback: remove any persistent notes that reference this file
                    try:
                        self.persistent_notes = [pn for pn in self.persistent_notes if pn.get('file') != str(self.current_file)]
                        self._save_persistent_notes()
                    except Exception:
                        pass
        except Exception:
            pass

        # redraw
        try:
            self.canvas.draw()
        except Exception:
            pass
        # clear selection
        try:
            self._selected_note = None
        except Exception:
            pass

    def _show_note_editor(self, idx: int, row):
        """Open a small popup to view/edit note for point at index idx (in last_plot_df)."""
        win = tk.Toplevel(self.master)
        win.title('메모')
        win.geometry('480x320')

        time_val = row[self._last_time_col]
        val = row[self._last_value_col]

        ttk.Label(win, text=f'시간: {time_val}').pack(anchor='w', padx=8, pady=(8, 2))
        ttk.Label(win, text=f'값: {val}').pack(anchor='w', padx=8, pady=(0, 8))

        ttk.Label(win, text='메모:').pack(anchor='w', padx=8)
        txt = tk.Text(win, height=6)
        txt.pack(fill='both', expand=1, padx=8, pady=4)
        current_meta = self.notes.get(idx, {})
        current_text = current_meta.get('text', '') if isinstance(current_meta, dict) else (current_meta or '')
        # Pre-fill the text box with X/Y values as default content
        time_str = f"X={row[self._last_time_col]}"
        val_str = f"Y={row[self._last_value_col]}"
        default_text = f"{time_str}, {val_str}\n" + (current_text or '')
        txt.insert('1.0', default_text)

        # When editing, do not allow manual offset; annotation is placed at the point initially.
        def _save_and_close():
            note = txt.get('1.0', tk.END).strip()
            meta = self.notes.get(idx, {'text': '', 'offset': (0, 0)})
            meta['text'] = note
            # keep existing offset if present, otherwise default to (0,0)
            meta.setdefault('offset', meta.get('offset', (0, 0)))
            if note:
                self.notes[idx] = meta
                # recreate annotation at current offset (default 0,0)
                try:
                    old = self.note_artists.get(idx)
                    if old is not None:
                        try:
                            old.remove()
                        except Exception:
                            pass
                        self.note_artists.pop(idx, None)
                    t = row[self._last_time_col]
                    v = row[self._last_value_col]
                    offset = tuple(meta.get('offset', (0, 0)))
                    # only draw arrow if offset is non-zero
                    arrowprops = dict(arrowstyle='->') if offset != (0, 0) else None
                    ann = self.ax.annotate(meta['text'], xy=(t, v), xytext=offset, textcoords='offset points', picker=5,
                                           arrowprops=arrowprops,
                                           bbox=dict(boxstyle='round', fc='w', alpha=0.8), fontsize=8)
                    self.note_artists[idx] = ann
                    self.canvas.draw()
                except Exception:
                    pass
                # store persistent note (file + time + value + offset + text)
                try:
                    if self.current_file is not None:
                        tval = row[self._last_time_col]
                        # convert time to ISO if Timestamp
                        try:
                            t_iso = pd.to_datetime(tval).isoformat()
                        except Exception:
                            t_iso = str(tval)
                        pnote = {'file': str(self.current_file), 'time': t_iso, 'value': str(row[self._last_value_col]),
                                 'offset': list(meta.get('offset', (0, 0))), 'text': meta.get('text', '')}
                        # replace existing same-file+time note
                        self.persistent_notes = [pn for pn in self.persistent_notes if not (pn.get('file') == pnote['file'] and pn.get('time') == pnote['time'])]
                        self.persistent_notes.append(pnote)
                        self._save_persistent_notes()
                except Exception:
                    pass
            else:
                # remove note if empty
                if idx in self.notes:
                    del self.notes[idx]
                old = self.note_artists.get(idx)
                if old is not None:
                    try:
                        old.remove()
                    except Exception:
                        pass
                    self.note_artists.pop(idx, None)
                    self.canvas.draw()
            win.destroy()

        btn_frame = ttk.Frame(win)
        btn_frame.pack(fill='x', padx=8, pady=6)
        ttk.Button(btn_frame, text='저장', command=_save_and_close).pack(side='right')
        ttk.Button(btn_frame, text='닫기', command=win.destroy).pack(side='right', padx=(0, 6))

    def export_notes(self):
        """Export notes as CSV with columns: time, value, note"""
        if not getattr(self, 'notes', None):
            messagebox.showinfo('메모 없음', '내보낼 메모가 없습니다.')
            return
        out = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV files', '*.csv')])
        if not out:
            return
        try:
            # build rows from last_plot_df
            df = getattr(self, 'last_plot_df', None)
            rows = []
            for idx, meta in self.notes.items():
                if df is None or idx < 0 or idx >= len(df):
                    continue
                r = df.loc[idx]
                text = meta.get('text') if isinstance(meta, dict) else meta
                rows.append({'time': r[self._last_time_col], 'value': r[self._last_value_col], 'note': text})
            import csv as _csv
            with open(out, 'w', newline='', encoding='utf-8') as fh:
                writer = _csv.DictWriter(fh, fieldnames=['time', 'value', 'note'])
                writer.writeheader()
                for r in rows:
                    writer.writerow(r)
            messagebox.showinfo('내보내기 완료', f'메모를 내보냈습니다: {out}')
        except Exception as e:
            messagebox.showerror('내보내기 실패', f'메모 내보내기 중 오류: {e}')

    def save_png(self):
        if self.df is None:
            messagebox.showinfo('알림', '먼저 CSV 파일을 불러오고 플롯하세요.')
            return
        out = filedialog.asksaveasfilename(defaultextension='.png', filetypes=[('PNG image', '*.png')])
        if not out:
            return
        try:
            self.fig.savefig(out, dpi=150)
            messagebox.showinfo('저장 완료', f'그래프를 저장했습니다: {out}')
            self.set_status(f'저장: {out}')
        except Exception as e:
            messagebox.showerror('저장 오류', f'저장 중 오류: {e}')
            self.set_status('저장 실패')


def main():
    root = tk.Tk()
    app = CSVPlotGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
