import os
import csv

DATASETS = [
    "quran_asr_dataset_Prof",
    "quran_asr_dataset"
]

def check_dataset(dataset_path):
    print("\n" + "="*60)
    print("Checking Dataset:", dataset_path)
    print("="*60)

    audio_dir = os.path.join(dataset_path, "audio")

    if not os.path.exists(audio_dir):
        print("Audio folder missing:", audio_dir)
        return

    splits = ["train.csv", "val.csv", "test.csv"]

    total_samples = 0
    missing_files = 0
    bad_labels = 0
    reciters = set()

    for split in splits:
        path = os.path.join(dataset_path, split)

        if not os.path.exists(path):
            print(f"{split} not found")
            continue

        print(f"\nChecking {split}...")

        with open(path, encoding="utf-8") as f:
            reader = csv.DictReader(f)

            count = 0
            for row in reader:
                count += 1
                total_samples += 1

                file_path = row["file"]
                text = row["text"]

                full_audio_path = os.path.join(dataset_path, file_path)

                # Check file exists
                if not os.path.exists(full_audio_path):
                    missing_files += 1
                    print("Missing audio:", full_audio_path)

                # Check label
                if not text.strip():
                    bad_labels += 1
                    print("Empty label:", file_path)

                # Extract reciter
                filename = os.path.basename(file_path)
                reciter = filename.split("_001")[0]
                reciters.add(reciter)

            print("Samples:", count)

    print("\nSummary")
    print("-----------------------------")
    print("Total samples:", total_samples)
    print("Unique reciters:", len(reciters))
    print("Missing audio files:", missing_files)
    print("Bad labels:", bad_labels)

    print("\nReciters found:")
    for r in sorted(reciters):
        print(" -", r)


for dataset in DATASETS:
    if os.path.exists(dataset):
        check_dataset(dataset)
    else:
        print("\nDataset not found:", dataset)