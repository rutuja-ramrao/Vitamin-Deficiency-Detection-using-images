import os
import csv

IMAGE_ROOT = "data/images"
CSV_PATH = "data/labels.csv"

rows = []
for folder in os.listdir(IMAGE_ROOT):
    folder_path = os.path.join(IMAGE_ROOT, folder)
    if not os.path.isdir(folder_path):
        continue
    for img in os.listdir(folder_path):
        if img.lower().endswith(('.jpg', '.jpeg', '.png')):
            rows.append([f"{folder}/{img}", folder])

with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["filename", "label"])
    writer.writerows(rows)

print("labels.csv generated with", len(rows), "images.")
