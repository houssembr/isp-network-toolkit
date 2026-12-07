
#!/usr/bin/env python3
"""
ISP Network Toolkit
Open-source network diagnostics toolkit.
Version: 1.0.0
"""

import argparse
import json
import platform
import socket
import subprocess
import time
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


def dns_lookup(host):
    """Resolve a hostname into IP addresses."""
    try:
        results = socket.getaddrinfo(host, None)
        addresses = sorted(set(item[4][0] for item in results))

        return {
            "status": "success",
            "addresses": addresses
        }
    except socket.gaierror as error:
        return {
            "status": "failed",
            "error": str(error)
        }


def ping_test(host, timeout):
    """Test basic network connectivity."""
    system = platform.system().lower()

    if system == "windows":
        command = ["ping", "-n", "1", "-w", str(int(timeout * 1000)), host]
    else:
        command = ["ping", "-c", "1", "-W", str(max(1, int(timeout))), host]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout + 2
        )

        return {
            "status": "success" if result.returncode == 0 else "failed",
            "output": result.stdout.strip()
        }

    except (subprocess.TimeoutExpired, OSError) as error:
        return {
            "status": "failed",
            "error": str(error)
        }


def tcp_port_check(host, port, timeout):
    """Check TCP port connectivity."""
    start = time.perf_counter()

    try:
        with socket.create_connection((host, port), timeout=timeout):
            elapsed = round((time.perf_counter() - start) * 1000, 2)

            return {
                "status": "success",
                "port": port,
                "response_time_ms": elapsed
            }

    except OSError as error:
        return {
            "status": "failed",
            "port": port,
            "error": str(error)
        }


def http_check(url, timeout):
    """Check HTTP or HTTPS availability."""
    try:
        request = Request(
            url,
            headers={"User-Agent": "ISP-Network-Toolkit/1.0"}
        )

        start = time.perf_counter()

        with urlopen(request, timeout=timeout) as response:
            elapsed = round((time.perf_counter() - start) * 1000, 2)

            return {
                "status": "success",
                "http_code": response.status,
                "response_time_ms": elapsed
            }

    except HTTPError as error:
        return {
            "status": "failed",
            "http_code": error.code,
            "error": str(error)
        }

    except (URLError, OSError, ValueError) as error:
        return {
            "status": "failed",
            "error": str(error)
        }


def run_diagnostics(host, port, timeout, url):
    """Run all network diagnostic tests."""

    print("\n====================================")
    print("       ISP NETWORK TOOLKIT")
    print("====================================")
    print(f"Target: {host}")
    print(f"Date:   {datetime.now().astimezone()}")
    print("------------------------------------")

    print("[1/5] DNS Lookup...")
    dns = dns_lookup(host)

    print("[2/5] Ping Test...")
    ping = ping_test(host, timeout)

    print("[3/5] TCP Port Check...")
    tcp = tcp_port_check(host, port, timeout)

    print("[4/5] HTTP/HTTPS Check...")
    http = http_check(url, timeout)

    results = {
        "tool": "ISP Network Toolkit",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "target": host,
        "tests": {
            "dns_lookup": dns,
            "ping": ping,
            "tcp_port": tcp,
            "http_check": http
        }
    }

    print("\n====================================")
    print("           RESULTS")
    print("====================================")

    for name, result in results["tests"].items():
        print(f"{name}: {result['status'].upper()}")

    print("====================================")

    return results


def main():
    parser = argparse.ArgumentParser(
        description="ISP Network Toolkit - Network diagnostics"
    )

    parser.add_argument(
        "host",
        help="Target hostname or IP address"
    )

    parser.add_argument(
        "--port",
        type=int,
        default=443,
        help="TCP port to test (default: 443)"
    )

    parser.add_argument(
        "--timeout",
        type=float,
        default=3,
        help="Timeout in seconds (default: 3)"
    )

    parser.add_argument(
        "--url",
        help="HTTP/HTTPS URL to test (default: https://HOST)"
    )

    parser.add_argument(
        "--output",
        default="network_report.json",
        help="JSON report filename"
    )

    args = parser.parse_args()

    if not 1 <= args.port <= 65535 or args.timeout <= 0:
        parser.error("Port must be 1-65535 and timeout must be positive.")

    url = args.url or f"https://{args.host}"

    results = run_diagnostics(
        args.host,
        args.port,
        args.timeout,
        url
    )

    with open(args.output, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print(f"\nReport saved: {args.output}")


if __name__ == "__main__":
    main()
