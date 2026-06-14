import os
import requests
import csv
import random
from tqdm import tqdm

OUTPUT_DIR = "quran_asr_dataset"
AUDIO_DIR = os.path.join(OUTPUT_DIR, "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)

BASE_URL = "https://everyayah.com/data"

SURAH = "001"
NUM_AYAHS = 7

# Cleaned reciter list (only real ones)
RECITERS = [
    "Abdul_Basit_Mujawwad_128kbps",
    "Abdul_Basit_Murattal_192kbps",
    "Abdullaah_3awwaad_Al-Juhaynee_128kbps",
    "Abdurrahmaan_As-Sudais_192kbps",
    "Alafasy_128kbps",
    "Hudhaify_128kbps",
    "Husary_128kbps",
    "Husary_128kbps_Mujawwad",
    "MaherAlMuaiqly128kbps",
    "Minshawy_Murattal_128kbps",
    "Minshawy_Mujawwad_192kbps",
    "Muhammad_Ayyoub_128kbps",
    "Muhammad_Jibreel_128kbps",
    "Saood_ash-Shuraym_128kbps",
    "Yasser_Ad-Dussary_128kbps",
]

# Download diacritized Quran text
print("Downloading Quran text...")
quran_api = "https://api.alquran.cloud/v1/surah/1/quran-uthmani"
ayahs = requests.get(quran_api).json()["data"]["ayahs"]
ayah_text = {a["numberInSurah"]: a["text"] for a in ayahs}

dataset = []

def download(url, path):
    r = requests.get(url, stream=True, timeout=60)
    if r.status_code != 200:
        return False

    total = int(r.headers.get("content-length", 0))

    with open(path, "wb") as f, tqdm(
        total=total,
        desc=os.path.basename(path),
        unit="B",
        unit_scale=True,
        leave=False
    ) as bar:
        for chunk in r.iter_content(8192):
            f.write(chunk)
            bar.update(len(chunk))

    return True


print("\nStarting downloads...\n")

for reciter in RECITERS:
    print(f"Reciter: {reciter}")

    for ayah in range(1, NUM_AYAHS + 1):
        ayah_str = str(ayah).zfill(3)
        filename = f"{SURAH}{ayah_str}.mp3"

        url = f"{BASE_URL}/{reciter}/{filename}"
        save_name = f"{reciter}_{filename}"
        path = os.path.join(AUDIO_DIR, save_name)

        if download(url, path):
            dataset.append({
                "file": f"audio/{save_name}",
                "text": ayah_text[ayah]
            })
        else:
            print("Missing:", url)

print("\nDownloaded samples:", len(dataset))

# Shuffle
random.shuffle(dataset)

train_end = int(0.8 * len(dataset))
val_end = int(0.9 * len(dataset))

train = dataset[:train_end]
val = dataset[train_end:val_end]
test = dataset[val_end:]

def save_csv(name, rows):
    path = os.path.join(OUTPUT_DIR, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["file", "text"])
        writer.writeheader()
        writer.writerows(rows)

save_csv("train.csv", train)
save_csv("val.csv", val)
save_csv("test.csv", test)

print("\nDataset Ready!")
print("Train:", len(train))
print("Val:", len(val))
print("Test:", len(test))