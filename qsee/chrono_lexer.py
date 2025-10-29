import sys
import time

# Define symbolic time flows
def expand(symbols):
    return ''.join(chr((ord(c) + 3) % 256) for c in symbols)

def fracture(symbols):
    return ''.join(sorted(symbols))

def invert(symbols):
    return symbols[::-1]

def echo_log(entry):
    with open("entropy_echo.log", "a") as f:
        f.write(f"{time.time()} | {entry}\n")

# Chrono-interpretation engine
def chrono_lexer(file_path, flow, direction):
    with open(file_path, 'r') as f:
        data = f.read()

    echo_log(f"Applying flow: {flow} | Time: {direction}")

    if direction == "forward+∞":
        if flow == "expand":
            transformed = expand(data)
        elif flow == "fracture":
            transformed = fracture(data)
        else:
            transformed = data

    elif direction == "rewind":
        transformed = invert(data)

    else:
        transformed = data  # Default pass-through

    with open("transformed.si", "w") as f:
        f.write(transformed)

    echo_log(f"Transformation complete → output: transformed.si")

# CLI Entry
if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: chrono_lexer.py <input.si> <flow> <time>")
        sys.exit(1)

    chrono_lexer(sys.argv[1], sys.argv[2], sys.argv[3])
