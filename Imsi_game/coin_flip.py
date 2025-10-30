import random


def play():
    print("동전 뒤집기 게임: '앞' 또는 '뒤'를 맞춰보세요. 종료하려면 '종료' 입력")
    while True:
        guess = input("앞/뒤 입력: ").strip()
        if guess == "":
            print("입력이 비어 있습니다. '앞' 또는 '뒤'를 입력하세요.")
            continue
        if guess.lower() in ("종료", "exit", "quit"):
            print("게임을 종료합니다.")
            break

        # 간단한 정규화
        if guess in ("앞", "앞면", "heads", "h", "H"):
            normalized = "앞"
        elif guess in ("뒤", "뒷면", "tails", "t", "T"):
            normalized = "뒤"
        else:
            print("올바른 입력이 아닙니다. '앞' 또는 '뒤' 또는 '종료'를 입력하세요.")
            continue

        flip = random.choice(["앞", "뒤"])
        if normalized == flip:
            print(f"정답! 동전은 {flip}였습니다.")
        else:
            print(f"아쉽네요. 동전은 {flip}였습니다.")

        again = input("한 번 더? (엔터=계속, 종료=종료): ").strip()
        if again.lower() in ("종료", "exit", "quit", "no", "n"):
            print("게임을 종료합니다.")
            break


if __name__ == '__main__':
    play()
