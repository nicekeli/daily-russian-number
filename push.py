import os
import random
import datetime
import urllib.request
import urllib.parse


def send_serverchan(title: str, desp: str) -> None:
    key = os.environ["SERVERCHAN_SENDKEY"]
    data = urllib.parse.urlencode({
        "title": title,
        "desp": desp,
    }).encode("utf-8")

    req = urllib.request.Request(
        f"https://sctapi.ftqq.com/{key}.send",
        data=data,
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        print(resp.read().decode("utf-8"))


def chinese_number(n: int) -> str:
    digits = "零一二三四五六七八九"
    units = ["", "十", "百", "千"]
    big_units = ["", "万", "亿"]

    if n == 0:
        return "零"

    def four(num: int) -> str:
        s = ""
        zero = False
        for i in range(3, -1, -1):
            d = (num // (10 ** i)) % 10
            if d:
                if zero and s:
                    s += "零"
                s += digits[d] + units[i]
                zero = False
            else:
                if s:
                    zero = True
        return s

    groups = []
    x = n
    while x > 0:
        groups.append(x % 10000)
        x //= 10000

    res = ""
    for i in range(len(groups) - 1, -1, -1):
        g = groups[i]
        if g:
            part = four(g)
            if res and g < 1000 and not res.endswith("零"):
                res += "零"
            res += part + big_units[i]
        else:
            if res and not res.endswith("零"):
                res += "零"

    res = res.rstrip("零")
    if res.startswith("一十"):
        res = res[1:]
    return res


def chinese_mixed(n: int) -> str:
    """题目用的混合读数形式，如 59万7千321。"""
    if n < 10000:
        if n >= 1000:
            q, r = divmod(n, 1000)
            return f"{q}千{r}" if r else f"{q}千"
        return str(n)

    wan, rem = divmod(n, 10000)
    s = f"{wan}万"
    if rem:
        qian, rest = divmod(rem, 1000)
        if qian:
            s += f"{qian}千"
        if rest:
            s += str(rest)
    return s


ONES_M = ["", "один", "два", "три", "четыре", "пять", "шесть", "семь", "восемь", "девять"]
ONES_F = ["", "одна", "две", "три", "четыре", "пять", "шесть", "семь", "восемь", "девять"]
TEENS = [
    "десять", "одиннадцать", "двенадцать", "тринадцать", "четырнадцать",
    "пятнадцать", "шестнадцать", "семнадцать", "восемнадцать", "девятнадцать",
]
TENS = ["", "", "двадцать", "тридцать", "сорок", "пятьдесят", "шестьдесят", "семьдесят", "восемьдесят", "девяносто"]
HUNDREDS = ["", "сто", "двести", "триста", "четыреста", "пятьсот", "шестьсот", "семьсот", "восемьсот", "девятьсот"]


def ru_triplet(n: int, feminine: bool = False) -> str:
    if n == 0:
        return ""
    parts = []
    h = n // 100
    if h:
        parts.append(HUNDREDS[h])

    rem = n % 100
    if rem >= 20:
        t = rem // 10
        parts.append(TENS[t])
        o = rem % 10
        if o:
            parts.append((ONES_F if feminine else ONES_M)[o])
    elif rem >= 10:
        parts.append(TEENS[rem - 10])
    elif rem > 0:
        parts.append((ONES_F if feminine else ONES_M)[rem])

    return " ".join(parts)


def ru_plural(n: int, forms: tuple[str, str, str]) -> str:
    n100 = n % 100
    if 11 <= n100 <= 14:
        return forms[2]
    n10 = n % 10
    if n10 == 1:
        return forms[0]
    if 2 <= n10 <= 4:
        return forms[1]
    return forms[2]


def russian_number(n: int) -> str:
    if n == 0:
        return "ноль"

    parts = []
    millions = n // 1_000_000
    thousands = (n // 1000) % 1000
    units = n % 1000

    if millions:
        parts.append(ru_triplet(millions, False))
        parts.append(ru_plural(millions, ("миллион", "миллиона", "миллионов")))

    if thousands:
        parts.append(ru_triplet(thousands, True))
        parts.append(ru_plural(thousands, ("тысяча", "тысячи", "тысяч")))

    if units:
        parts.append(ru_triplet(units, False))

    return " ".join(p for p in parts if p)


def main() -> None:
    mode = os.environ["MODE"]       # question / answer
    batch = os.environ["BATCH"]     # am / pm

    date_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    seed = f"{date_str}-{batch}"

    rng = random.Random(seed)
    numbers = rng.sample(range(10000, 1_000_000_000), 5)

    # 固定覆盖三种形式：纯数字、中文混合读数、俄语书写
    forms = ["numeric", "mixed", "russian", "numeric", "mixed"]
    rng.shuffle(forms)

    time_label = {
        ("am", "question"): "08:30 题目",
        ("am", "answer"): "09:00 答案",
        ("pm", "question"): "17:30 题目",
        ("pm", "answer"): "18:00 答案",
    }[(batch, mode)]

    title = f"大数中俄互译练习｜{time_label}"

    if mode == "question":
        lines = [title]
        for i, n in enumerate(numbers, 1):
            form = forms[i - 1]
            if form == "numeric":
                q = str(n)
            elif form == "mixed":
                q = chinese_mixed(n)
            else:
                q = russian_number(n)
            lines.append(f"{i}. {q}")
        desp = "\n\n".join(lines)
    else:
        lines = [title]
        for i, n in enumerate(numbers, 1):
            lines.append(
                f"{i}｜{n}｜{chinese_number(n)}｜{russian_number(n)}"
            )
        desp = "\n\n".join(lines)

    send_serverchan(title, desp)
    print(f"sent: {title}")


if __name__ == "__main__":
    main()
