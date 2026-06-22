import pandas as pd
import re
from collections import Counter
from pymorphy3 import MorphAnalyzer

print("Загрузка файла...")

# =====================
# Чтение Excel
# =====================


df = pd.read_excel("книга.xlsx")

print("\nСтолбцы в файле:")
print(df.columns.tolist())

# Берём первый столбец автоматически
review_column = df.columns[0]

reviews = df[review_column].dropna().astype(str)

print(f"\nКоличество отзывов: {len(reviews)}")

# =====================
# Подготовка текста
# =====================

morph = MorphAnalyzer()

stop_words = {
    "и", "в", "во", "на", "с", "со", "по",
    "для", "а", "но", "что", "это", "как",
    "же", "бы", "не", "да", "к", "из",
    "за", "от", "до", "у", "о", "об",
    "при", "мы", "вы", "они", "он",
    "она", "оно", "я", "ты"
}


def preprocess(text):
    text = text.lower()

    words = re.findall(r"[а-яё]+", text)

    result = []

    for word in words:

        if len(word) < 3:
            continue

        normal = morph.parse(word)[0].normal_form

        if normal not in stop_words:
            result.append(normal)

    return result


# =====================
# Тональность
# =====================

positive_words = {
    "отличный",
    "хороший",
    "быстрый",
    "удобный",
    "качественный",
    "довольный",
    "приятный",
    "замечательный",
    "рекомендовать",
    "нравиться"
}

negative_words = {
    "плохой",
    "ужасный",
    "долгий",
    "проблема",
    "обман",
    "задержка",
    "разочарование",
    "сломаться",
    "отмена",
    "дорогой"
}


def sentiment(text):

    words = preprocess(text)

    pos = sum(1 for w in words if w in positive_words)
    neg = sum(1 for w in words if w in negative_words)

    if pos > neg:
        return "Положительный"

    if neg > pos:
        return "Отрицательный"

    return "Нейтральный"


df["Тональность"] = reviews.apply(sentiment)

print("\nТональность отзывов:")
print(df["Тональность"].value_counts())

# =====================
# Ключевые слова
# =====================

all_words = []

for review in reviews:
    all_words.extend(preprocess(review))

top_words = Counter(all_words).most_common(20)

print("\nТОП-20 слов:")

for word, count in top_words:
    print(word, "-", count)

# =====================
# Поиск проблем
# =====================

problem_keywords = [
    "доставка",
    "поддержка",
    "заказ",
    "сервис",
    "гарантия",
    "возврат",
    "ремонт",
    "магазин",
    "сотрудник",
    "очередь"
]

problem_counter = Counter()

for review in reviews:

    words = set(preprocess(review))

    for keyword in problem_keywords:

        if keyword in words:
            problem_counter[keyword] += 1

print("\nОсновные проблемы:")

for problem, count in problem_counter.most_common():
    print(problem, "-", count)

# =====================
# Сохранение результатов
# =====================

df.to_excel("dns_analysis.xlsx", index=False)

print("\nГотово!")
print("Результаты сохранены в dns_analysis.xlsx")