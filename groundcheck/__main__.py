import argparse
import json

from . import check_groundedness


def main():
    parser = argparse.ArgumentParser(description="Check an answer against reference text.")
    parser.add_argument("--reference", required=True)
    parser.add_argument("--answer", required=True)
    args = parser.parse_args()
    try:
        result = check_groundedness(args.reference, args.answer)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
