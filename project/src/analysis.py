import os
import numpy as np
import matplotlib.pyplot as plt
from load_data import load_csv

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
    fig.savefig("charts/1_score_by_age.png", dpi=160, bbox_inches="tight")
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
    fig.savefig("charts/2_distance_by_class.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 3. Гистограмма — распределение возраста пассажиров
    ages = [r["age"] for r in data]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(ages, bins=25, color="cornflowerblue", edgecolor="black")
    ax.set_title("Распределение возраста пассажиров")
    ax.set_xlabel("Возраст (лет)")
    ax.set_ylabel("Количество пассажиров")
    fig.savefig("charts/3_age_hist.png", dpi=160, bbox_inches="tight")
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
    fig.savefig("charts/4_distance_vs_delay.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
