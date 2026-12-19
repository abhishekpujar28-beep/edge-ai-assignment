"""Minimal physical-board communication smoke test.

Run once per ESP32 serial port after uploading the starter sketch:
    python smoke_test.py COM7
    python smoke_test.py COM8 --baud 921600
"""

import argparse

from board_link import Board


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("port", help="ESP32 port, for example COM7")
    parser.add_argument("--baud", type=int, default=921600)
    args = parser.parse_args()

    board = Board(args.port, baud=args.baud, timeout=3.0)
    try:
        if not board.ping():
            raise RuntimeError("PING did not return PONG")
        print("PING: PONG")
        info = board.info()
        print("INFO:")
        for key, value in info.items():
            print(f"  {key}={value}")
        print("SMOKE TEST: PASS")
    finally:
        board.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
