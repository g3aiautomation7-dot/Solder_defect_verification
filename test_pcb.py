
from pathlib import Path

from pcb_identity import (
    DEVICE,
    extract_embedding,
    cosine_similarity,
)


# ============================================================
# CONFIGURATION: ENTER YOUR IMAGE PATHS
# ============================================================

REFERENCE_IMAGE_PATH = r"C:\Users\SM 470\Downloads\PCB_Without_label.jpeg"

# Add individual test image paths here.
TEST_IMAGE_PATHS = [
    r"C:\Users\SM 470\Downloads\PCB_Without_label.jpeg",
    r"C:\Users\SM 470\Downloads\Gemini_Generated_Image_pl0c5bpl0c5bpl0c.png",
    r"C:\Users\SM 470\Downloads\test_1.jpg",
    r"C:\Users\SM 470\Downloads\test_2.jpg",
    r"C:\Users\SM 470\Downloads\test_3.jpg"
]

# Provisional threshold. Calibrate with your actual PCB images.
SIMILARITY_THRESHOLD = 0.90


def main():
    reference_path = Path(REFERENCE_IMAGE_PATH)

    if not reference_path.is_file():
        print(f"ERROR: Reference image not found:\n{reference_path}")
        return

    print("=" * 60)
    print("PCB IDENTITY VERIFICATION")
    print("=" * 60)
    print(f"Device: {DEVICE}")
    print(f"Reference image: {reference_path}")
    print(f"Threshold: {SIMILARITY_THRESHOLD:.2f}")

    # Extract reference features once.
    print("\nExtracting reference image features...")
    reference_embedding = extract_embedding(reference_path)
    print("Reference features extracted successfully.")

    for test_path_string in TEST_IMAGE_PATHS:
        test_path = Path(test_path_string)

        print("\n" + "-" * 60)
        print(f"Test image: {test_path}")

        if not test_path.is_file():
            print("RESULT: ERROR - Test image not found")
            continue

        try:
            test_embedding = extract_embedding(test_path)

            similarity = cosine_similarity(
                reference_embedding,
                test_embedding,
            )

            print(f"Similarity score: {similarity:.4f}")
            print(f"Similarity percentage: {similarity * 100:.2f}%")

            if similarity >= SIMILARITY_THRESHOLD:
                print("RESULT: SIMILAR - PCB model appears to match")
            else:
                print("RESULT: NOT SIMILAR - PCB model may be different")

        except Exception as exc:
            print(f"RESULT: ERROR - {exc}")

    print("\n" + "=" * 60)
    print("COMPARISON COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
