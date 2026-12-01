import re

PATTERN = re.compile(
    r"\[\s*\d+\]\s+"
    r"([\d.]+)-([\d.]+)\s+sec\s+"
    r"([\d.]+)\s+MBytes\s+"
    r"([\d.]+)\s+Mbits/sec"
)

def parse_iperf(output):
    results = []
    for line in output.splitlines():
        match = PATTERN.search(line)
        if not match:
            continue
        start, end, transfer, bitrate = map(float, match.groups())
        if not 0.5 <= end - start <= 1.5:
            continue
        results.append({
            "Interval": f"{start:.0f}-{end:.0f}",
            "Transfer": transfer,
            "Bitrate": bitrate,
        })
    return results