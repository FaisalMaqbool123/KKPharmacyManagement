"""
License Key Generator
Administrative tool for generating license keys.
"""

import random
import string
from datetime import datetime


def generate_license_key(duration: str = "1YR") -> str:
    """
    Generate a license key.

    Args:
        duration: "1YR" for 1 year or "LIFETIME" for permanent

    Returns:
        License key string
    """
    year = datetime.now().year
    code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))

    if duration.upper() not in ["1YR", "LIFETIME"]:
        duration = "1YR"

    license_key = f"KKP-{year}-{code}-{duration.upper()}"
    return license_key


def main():
    """Interactive license generator."""
    print("=" * 60)
    print("KK Pharmacy - License Key Generator")
    print("=" * 60)
    print("\nThis tool generates license keys for client activation.")
    print("\nDeveloper Override Key: KKP-2026-DEV-MASTER-OVERRIDE")
    print("(Use this key for unlimited development/testing access)")
    print("\n" + "=" * 60)

    while True:
        print("\n\nSelect license type:")
        print("  [1] 1 Year License")
        print("  [2] Lifetime License")
        print("  [3] Generate Multiple Keys")
        print("  [0] Exit")

        choice = input("\nEnter choice: ").strip()

        if choice == "0":
            print("\nExiting...")
            break

        elif choice == "1":
            key = generate_license_key("1YR")
            print(f"\n✅ Generated 1-Year License Key:")
            print(f"   {key}")
            print(f"\n   Valid until: {datetime.now().year + 1}")

        elif choice == "2":
            key = generate_license_key("LIFETIME")
            print(f"\n✅ Generated Lifetime License Key:")
            print(f"   {key}")
            print(f"\n   Valid until: 2099 (Lifetime)")

        elif choice == "3":
            try:
                count = int(input("\nHow many keys to generate? "))
                duration = input("Duration (1YR/LIFETIME): ").strip().upper()

                if duration not in ["1YR", "LIFETIME"]:
                    duration = "1YR"

                print(f"\n✅ Generated {count} {duration} License Keys:")
                print("-" * 40)

                for i in range(count):
                    key = generate_license_key(duration)
                    print(f"   {i+1}. {key}")

                # Save to file
                save = input("\nSave to file? (y/n): ").strip().lower()
                if save == 'y':
                    filename = f"license_keys_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                    with open(filename, 'w') as f:
                        f.write("KK Pharmacy Management System - License Keys\n")
                        f.write("=" * 60 + "\n")
                        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                        f.write(f"Duration: {duration}\n")
                        f.write("=" * 60 + "\n\n")

                        for i in range(count):
                            key = generate_license_key(duration)
                            f.write(f"{i+1}. {key}\n")

                    print(f"\n✅ Keys saved to: {filename}")

            except ValueError:
                print("\n❌ Invalid input!")

        else:
            print("\n❌ Invalid choice!")

    print("\n" + "=" * 60)
    print("License Key Format:")
    print("  KKP-YEAR-CODE-DURATION")
    print("\nExamples:")
    print("  • KKP-2026-A1B2-1YR       (1 year license)")
    print("  • KKP-2026-X9Y8-LIFETIME  (permanent license)")
    print("=" * 60)


if __name__ == "__main__":
    main()