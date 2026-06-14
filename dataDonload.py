import os
import requests
from tqdm import tqdm
import csv

BASE_URL = "https://everyayah.com/data"
RECITERS = [
    "Abdul_Basit_Mujawwad_128kbps",
    "Alafasy_128kbps",
    "Husary_128kbps"
]

SURA = "001"
NUM_AYAHS = 8

OUTPUT_DIR = "everyayah_subset"
AUDIO_DIR = os.path.join(OUTPUT_DIR, "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)

metadata = []

def download_file(url, filepath):
    r = requests.get(url, stream=True, timeout=30)
    total = int(r.headers.get('content-length', 0))

    with open(filepath, 'wb') as f, tqdm(
        desc=os.path.basename(filepath),
        total=total,
        unit='B',
        unit_scale=True
    ) as bar:
        for chunk in r.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
                bar.update(len(chunk))

for reciter in RECITERS:
    print(f"\nDownloading reciter: {reciter}")

    for ayah in range(1, NUM_AYAHS + 1):
        ayah_str = str(ayah).zfill(3)
        filename = f"{SURA}{ayah_str}.mp3"

        url = f"{BASE_URL}/{reciter}/{filename}"
        save_name = f"{reciter}_{filename}"
        filepath = os.path.join(AUDIO_DIR, save_name)

        try:
            download_file(url, filepath)

            metadata.append({
                "file": save_name,
                "surah": 1,
                "ayah": ayah,
                "reciter": reciter
            })

        except Exception as e:
            print("Failed:", url, e)

csv_path = os.path.join(OUTPUT_DIR, "metadata.csv")

with open(csv_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["file", "surah", "ayah", "reciter"])
    writer.writeheader()
    writer.writerows(metadata)

print("\nDataset ready!")
print("Location:", OUTPUT_DIR)