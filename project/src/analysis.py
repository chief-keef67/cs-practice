import os
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from load_data import load_csv

# Определяем корневую папку проекта (на уровень выше папки src)
BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data" / "source.csv"
RESULTS_DIR = BASE_DIR / "results"
CHARTS_DIR = BASE_DIR / "charts"

def calc_average(rows, field):
    return sum(r[field] for r in rows) / len(rows)

def group_average(rows, group_field, value_field):
    sums = {}
    counts = {}
    for r in rows:
        key = r[group_field]
        sums[key] = sums.get(key, 0.0) + r[value_field]
        counts[key] = counts.get(key, 0) + 1
    return {k: sums[k] / counts[k] for k in sums}

def group_count(rows, group_field):
    counts = {}
    for r in rows:
        key = r[group_field]
        counts[key] = counts.get(key, 0) + 1
    return counts

def run_numpy_block(data):
    print("\n--- БЛОК NUMPY ---")
    distances = np.array([r["distance"] for r in data])
    print("Форма массива дистанций:", distances.shape)
    print(f"Средняя дистанция: {distances.mean():.2f}, Максимум: {distances.max():.2f}")

    # Булева маска: рейсы длиннее среднего
    above_avg = distances[distances > distances.mean()]
    print("Количество рейсов длиннее среднего:", len(above_avg))

    # Двумерный массив: дистанция и задержка вылета
    table = np.array([[r["distance"], r["dep_delay"]] for r in data])
    print("Форма двумерной таблицы:", table.shape)
    print("Первые 3 строки и 2 столбца:\n", table[:3, :2])

def build_charts(data, by_class_dist, by_decade_score):
    os.makedirs("charts", exist_ok=True)

    # 1. Линия — средняя оценка сервиса по возрастным группам (порядок по возрасту)
    decades = sorted(by_decade_score.keys())
    scores = [by_decade_score[d] for d in decades]
    labels = [f"{d}-{d+9}" for d in decades]

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(labels, scores, marker="o", color="teal", linewidth=2)
    ax.set_title("Средняя оценка сервиса по возрастным группам")
    ax.set_xlabel("Возрастная группа (лет)")
    ax.set_ylabel("Средний балл (из 5)")
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.savefig(CHARTS_DIR / "1_score_by_age.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 2. Столбцы — средняя дальность перелёта по классам обслуживания
    classes = list(by_class_dist.keys())
    dists = list(by_class_dist.values())

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(classes, dists, color=["#4C72B0", "#55A868", "#C44E52"])
    ax.set_ylim(bottom=0)  # Ось Y строго с нуля по ТЗ
    ax.set_title("Средняя дальность перелёта по классам")
    ax.set_xlabel("Класс обслуживания")
    ax.set_ylabel("Дистанция (мили)")
    fig.savefig(CHARTS_DIR / "2_distance_by_class.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 3. Гистограмма — распределение возраста пассажиров
    ages = [r["age"] for r in data]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(ages, bins=25, color="cornflowerblue", edgecolor="black")
    ax.set_title("Распределение возраста пассажиров")
    ax.set_xlabel("Возраст (лет)")
    ax.set_ylabel("Количество пассажиров")
    fig.savefig(CHARTS_DIR / "3_age_hist.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 4. Точечный график (Scatter) — дистанция vs задержка вылета (берем первые 1000 точек для читаемости)
    sample = data[:1000]
    x_dist = [r["distance"] for r in sample]
    y_delay = [r["dep_delay"] for r in sample]

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.scatter(x_dist, y_delay, alpha=0.4, color="darkorange")
    ax.set_title("Зависимость задержки вылета от дальности рейса (выборка 1000 рейсов)")
    ax.set_xlabel("Дальность перелёта (мили)")
    ax.set_ylabel("Задержка вылета (мин.)")
    fig.savefig(CHARTS_DIR / "4_distance_vs_delay.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

def main():
    os.makedirs("results", exist_ok=True)
    data = load_csv(CSV_PATH)

    # 1. Сколько строк прочитано
    total_rows = len(data)
    # 2. Среднее числового столбца (дальность полёта)
    avg_dist = calc_average(data, "distance")
    # 3. Категория с самым большим значением (класс с наибольшей средней дистанцией)
    by_class_dist = group_average(data, "travel_class", "distance")
    top_class = max(by_class_dist, key=by_class_dist.get)
    # 4. Значения по порядку (возрастные группы по десятилетиям)
    by_decade_score = group_average(data, "age_decade", "service_score")
    # 5. Сравнение двух групп (Business Travel vs Personal Travel по средней оценке сервиса)
    by_travel_score = group_average(data, "travel_type", "service_score")
    # 6. Вычисляемое поле (средний индекс бортового сервиса по всем пассажирам)
    overall_service = calc_average(data, "service_score")

    lines = [
        f"Строк прочитано из файла: {total_rows}",
        f"Средняя дальность перелёта: {avg_dist:.2f} миль",
        f"Класс с самой большой средней дистанцией: {top_class} ({by_class_dist[top_class]:.2f} миль)",
        f"Средняя оценка сервиса у пассажиров 30-39 лет: {by_decade_score.get(30, 0):.2f} из 5",
        f"Сравнение целей поездки (оценка сервиса): Business Travel = {by_travel_score.get('Business travel', 0):.2f} vs Personal Travel = {by_travel_score.get('Personal Travel', 0):.2f}",
        f"Средний индекс бортового сервиса (вычисляемое поле): {overall_service:.2f} из 5"
    ]

    output = "\n".join(lines)
    print(output)

    with open(RESULTS_DIR / "answers.txt", "w", encoding="utf-8") as f:
        f.write(output)

    run_numpy_block(data)
    build_charts(data, by_class_dist, by_decade_score)

if __name__ == "__main__":
    main()
