import time
import sys

SIGNAL_CYCLE = [
    ("Porur - Kundrathur", "RED", 90),
    ("Porur - Kundrathur", "YELLOW", 20),
    ("Porur - Kundrathur", "GREEN", 30),
    ("Bhai Kadai - Mangadu", "RED", 90),
    ("Bhai Kadai - Mangadu", "YELLOW", 20),
    ("Bhai Kadai - Mangadu", "GREEN", 30),
]

COLORS = {
    "RED": "\033[91m",
    "GREEN": "\033[92m",
    "YELLOW": "\033[93m",
    "RESET": "\033[0m",
}


def clear_line():
    sys.stdout.write("\r" + " " * 80 + "\r")
    sys.stdout.flush()


def print_signal(direction: str, color: str, remaining: int) -> None:
    clear_line()
    color_code = COLORS.get(color, COLORS["RESET"])
    sys.stdout.write(
        f"{color_code}{direction}: {color} ({remaining}s left){COLORS['RESET']}"
    )
    sys.stdout.flush()


def run_signal_cycle(cycle: list[tuple[str, str, int]]) -> None:
    while True:
        for direction, signal_color, duration in cycle:
            opposite = "Bhai Kadai - Mangadu" if direction == "Porur - Kundrathur" else "Porur - Kundrathur"
            if signal_color in {"GREEN", "YELLOW"}:
                print(f"\n{opposite}: RED")
            else:
                print(f"\n{opposite}: WAITING")

            for remaining in range(duration, 0, -1):
                print_signal(direction, signal_color, remaining)
                time.sleep(1)
            clear_line()
        print("\n--- Next cycle starting ---\n")


def print_instructions() -> None:
    print("Indian traffic signal simulation")
    print("- Porur - Kundrathur and Bhai Kadai - Mangadu directions alternate.")
    print("- RED lasts 90 seconds, then changes to YELLOW for 20 seconds, and GREEN lasts 30 seconds.")
    print("- Use Ctrl+C to stop the simulation.")


def main() -> None:
    print_instructions()
    try:
        run_signal_cycle(SIGNAL_CYCLE)
    except KeyboardInterrupt:
        print("\nSimulation stopped. Drive safely!")


if __name__ == "__main__":
    main()
