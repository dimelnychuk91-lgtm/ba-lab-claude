"""Перевіряє, що цитати з розділу «Змінити точно» справді є в документах.
Запуск з кореня репозиторію: python eval/change-impact/check_quotes.py <файл з відповіддю>"""
import glob, re, sys
sys.stdout.reconfigure(encoding="utf-8")
clean = lambda t: re.sub(r"\s+", " ", re.sub(r"[*`]", "", t))
docs = clean(" ".join(open(f, encoding="utf-8").read() for d in ("context", "decomposition", "ac", "data") for f in sorted(glob.glob(d + "/*.md"))))
answer = open(sys.argv[1], encoding="utf-8").read()
part = re.split(r"^## .*Змінити точно.*$", answer, flags=re.M)[1].split("\n## ")[0]
ok = bad = 0
for row in [r for r in part.splitlines() if r.startswith("|")][2:]:
    cells = [c.strip() for c in row.strip("|").split("|")]
    for q in re.findall(r"«([^»]+)»", cells[1]) or [cells[1]]:
        if clean(q).rstrip(".… ") in docs: ok += 1
        else: bad += 1; print("НЕ ЗНАЙДЕНО:", cells[0], "|", q)
print(f"Цитат у документах: {ok}, не знайдено: {bad}")
