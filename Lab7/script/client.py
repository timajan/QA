import argparse
import subprocess
from parser import parse_iperf

SERVER_IP = "10.10.10.1"

def client(server_ip):
    result = subprocess.run(
        ["iperf", "-c", server_ip, "-i", "1", "-t", "10", "-f", "m"],
        capture_output=True, text=True, timeout=20, check=False
    )
    return result.stdout, result.stderr, result.returncode

def main():
    arguments = argparse.ArgumentParser()
    arguments.add_argument("--min-transfer", type=float, default=2)
    arguments.add_argument("--min-bitrate", type=float, default=20)
    args = arguments.parse_args()
    try:
        output, error, returncode = client(SERVER_IP)
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f"FAIL: {exc}")
        raise SystemExit(1)
    if returncode != 0:
        print(f"FAIL: {error or output}")
        raise SystemExit(1)
    results = parse_iperf(output)
    if not results:
        print("FAIL: No intervals parsed")
        raise SystemExit(1)
    failed = False
    for item in results:
        passed = (item["Transfer"] > args.min_transfer
                  and item["Bitrate"] > args.min_bitrate)
        status = "PASS" if passed else "FAIL"
        print(f"{status} | {item['Interval']} sec | "
              f"Transfer: {item['Transfer']} MB | "
              f"Bitrate: {item['Bitrate']} Mbit/s")
        if not passed:
            failed = True
    print("\nTEST FAILED" if failed else "\nTEST PASSED")
    raise SystemExit(1 if failed else 0)

if __name__ == "__main__":
    main()

