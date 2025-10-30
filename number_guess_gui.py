import random
import tkinter as tk
from tkinter import messagebox


class NumberGuessGUI:
    def __init__(self, master, low=1, high=100):
        self.master = master
        self.low = low
        self.high = high
        self.reset_game()

        master.title("숫자 맞추기 (버튼식)")
        master.resizable(False, False)

        self.info_label = tk.Label(master, text=f"{self.low}부터 {self.high} 사이의 숫자를 맞춰보세요", font=(None, 12))
        self.info_label.grid(row=0, column=0, columnspan=3, pady=(10, 5))

        self.display_var = tk.StringVar(value='')
        self.display = tk.Label(master, textvariable=self.display_var, width=14, relief='sunken', font=(None, 18))
        self.display.grid(row=1, column=0, columnspan=3, pady=(0, 10))

        # 숫자 버튼들
        btn_cfg = {'width': 4, 'height': 2, 'font': (None, 12)}
        numbers = [1,2,3,4,5,6,7,8,9]
        for idx, num in enumerate(numbers):
            r = 2 + idx // 3
            c = idx % 3
            b = tk.Button(master, text=str(num), command=lambda n=num: self.append_digit(n), **btn_cfg)
            b.grid(row=r, column=c, padx=4, pady=4)

        zero_btn = tk.Button(master, text='0', command=lambda: self.append_digit(0), **btn_cfg)
        zero_btn.grid(row=5, column=1, padx=4, pady=4)

        clear_btn = tk.Button(master, text='지우기', command=self.clear_display, **btn_cfg)
        clear_btn.grid(row=5, column=0, padx=4, pady=4)

        enter_btn = tk.Button(master, text='입력', command=self.submit_guess, **btn_cfg)
        enter_btn.grid(row=5, column=2, padx=4, pady=4)

        # 상태 라벨
        self.status_var = tk.StringVar(value='시도: 0')
        self.status_label = tk.Label(master, textvariable=self.status_var)
        self.status_label.grid(row=6, column=0, columnspan=3, pady=(8, 10))

    def reset_game(self):
        self.secret = random.randint(self.low, self.high)
        self.attempts = 0
        self.display_var = getattr(self, 'display_var', tk.StringVar(value=''))
        # Ensure status_var exists for new games
        self.status_var = getattr(self, 'status_var', tk.StringVar(value='시도: 0'))

    def append_digit(self, digit):
        cur = self.display_var.get()
        # Prevent leading zeros
        if cur == '0':
            cur = ''
        if len(cur) >= 3:
            # prevent overly long input
            return
        self.display_var.set(cur + str(digit))

    def clear_display(self):
        self.display_var.set('')

    def submit_guess(self):
        txt = self.display_var.get().strip()
        if not txt:
            messagebox.showinfo('알림', "숫자를 입력하세요.")
            return
        try:
            guess = int(txt)
        except ValueError:
            messagebox.showerror('오류', '정수를 입력하세요.')
            self.clear_display()
            return

        if not (self.low <= guess <= self.high):
            messagebox.showwarning('범위 오류', f'{self.low}에서 {self.high} 사이의 숫자를 입력하세요.')
            return

        self.attempts += 1
        self.status_var.set(f'시도: {self.attempts}')

        if guess < self.secret:
            messagebox.showinfo('결과', '너무 작습니다.')
        elif guess > self.secret:
            messagebox.showinfo('결과', '너무 큽니다.')
        else:
            again = messagebox.askyesno('정답!', f'정답입니다! 시도 횟수: {self.attempts}. 다시 할까요?')
            if again:
                # reset fields and secret
                self.clear_display()
                self.reset_game()
                self.status_var.set('시도: 0')
            else:
                self.master.quit()


def main():
    root = tk.Tk()
    app = NumberGuessGUI(root, 1, 100)
    root.mainloop()


if __name__ == '__main__':
    main()
