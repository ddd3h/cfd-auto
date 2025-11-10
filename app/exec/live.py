from __future__ import annotations

import argparse


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", dest="dry_run", default="true")
    args = parser.parse_args()
    val = str(args.dry_run).lower() in {"true", "1", "yes", "y"}
    print(f"Live execution placeholder. dry_run={val}")


if __name__ == "__main__":
    main()
