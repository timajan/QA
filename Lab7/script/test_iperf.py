import os
from parser import parse_iperf

def test_iperf_client_connection(client):
    assert client.returncode == 0, (
        f"iperf failed: {client.stderr}\n{client.stdout}")
    assert not client.stderr.strip(), f"iperf stderr: {client.stderr}"
    results = parse_iperf(client.stdout)
    assert len(results) == 10, f"Expected 10 intervals, got {len(results)}"
    min_transfer = float(os.getenv("MIN_TRANSFER_MB", "2"))
    min_bitrate = float(os.getenv("MIN_BITRATE_MBPS", "20"))
    failed = []
    for item in results:
        transfer, bitrate = item["Transfer"], item["Bitrate"]
        passed = transfer > min_transfer and bitrate > min_bitrate
        print(f"{'PASS' if passed else 'FAIL'} | {item['Interval']} sec | "
              f"Transfer: {transfer} MB | Bitrate: {bitrate} Mbit/s")
        if not passed:
            failed.append(item)
    assert not failed, (
        f"{len(failed)} intervals failed. "
        f"Required: Transfer > {min_transfer} MB, "
        f"Bitrate > {min_bitrate} Mbit/s")