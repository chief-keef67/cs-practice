import csv

def load_csv(filepath):
    rows = []
    with open(filepath, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Нормализуем ключи на случай разного регистра или пробелов
            clean_row = {k.strip().lower().replace(" ", "_"): v.strip() for k, v in row.items()}

            # Пропускаем строки с пустыми критическими значениями
            if not clean_row.get("age") or not clean_row.get("flight_distance"):
                continue

            age = int(float(clean_row["age"]))
            distance = float(clean_row["flight_distance"])
            dep_delay = float(clean_row["departure_delay_in_minutes"] or 0)
            arr_delay = float(clean_row["arrival_delay_in_minutes"] or 0)

            # Оценки сервиса (от 0 до 5)
            service_cols = [
                "inflight_wifi_service",
                "food_and_drink",
                "seat_comfort",
                "inflight_entertainment",
                "cleanliness"
            ]
            scores = [float(clean_row[col]) for col in service_cols if clean_row.get(col)]

            # Вычисляемое поле (пункт 6): средняя оценка качества бортового сервиса
            avg_service_score = sum(scores) / len(scores) if scores else 0.0

            # Возрастная группа для упорядоченного анализа (пункт 4)
            age_decade = (age // 10) * 10  # Например: 20, 30, 40...

            rows.append({
                "gender": clean_row.get("gender", "Unknown"),
                "customer_type": clean_row.get("customer_type", "Unknown"),
                "age": age,
                "age_decade": age_decade,
                "travel_type": clean_row.get("type_of_travel", "Unknown"),
                "travel_class": clean_row.get("class", "Unknown"),
                "distance": distance,
                "dep_delay": dep_delay,
                "arr_delay": arr_delay,
                "service_score": avg_service_score,
                "satisfaction": clean_row.get("satisfaction", "Unknown")
            })
    return rows
