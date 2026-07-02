#!/usr/bin/env python3

import argparse
import csv
import json
import os
import time
from pathlib import Path

import requests


API_BASE = "https://api.dnsdumpster.com"
DELAY = 2


def request_api(url, api_key, params=None):
    headers = {
        "X-API-Key": api_key,
        "Accept": "application/json"
    }

    r = requests.get(url, headers=headers, params=params, timeout=30)

    if r.status_code == 429:
        raise Exception("Rate limit exceeded. Wait 2 seconds.")

    if r.status_code in [401, 403]:
        raise Exception("Invalid API key or access denied.")

    if r.status_code != 200:
        raise Exception(f"API error {r.status_code}: {r.text}")

    return r.json()


def domain_lookup(api_key, domain, pages=1, include_map=False):
    all_results = []

    for page in range(1, pages + 1):
        params = {"page": page}

        if include_map:
            params["map"] = 1

        url = f"{API_BASE}/domain/{domain}"
        print(f"[+] Checking {domain} page {page}")

        data = request_api(url, api_key, params)
        all_results.append(data)

        time.sleep(DELAY)

    return all_results


def banner_lookup(api_key, cidr):
    url = f"{API_BASE}/banners/{cidr}"
    print(f"[+] Checking banners: {cidr}")

    data = request_api(url, api_key)
    time.sleep(DELAY)

    return data


def extract_hosts(domain, results):
    rows = []

    for data in results:
        for record_type in ["a", "cname", "mx", "ns"]:
            for record in data.get(record_type, []):
                host = record.get("host", "")

                if not record.get("ips"):
                    rows.append({
                        "domain": domain,
                        "record_type": record_type.upper(),
                        "host": host,
                        "ip": "",
                        "asn": "",
                        "asn_name": "",
                        "asn_range": "",
                        "country": "",
                        "ptr": ""
                    })

                for ip_data in record.get("ips", []):
                    rows.append({
                        "domain": domain,
                        "record_type": record_type.upper(),
                        "host": host,
                        "ip": ip_data.get("ip", ""),
                        "asn": ip_data.get("asn", ""),
                        "asn_name": ip_data.get("asn_name", ""),
                        "asn_range": ip_data.get("asn_range", ""),
                        "country": ip_data.get("country", ""),
                        "ptr": ip_data.get("ptr", "")
                    })

    return rows


def print_summary(domain, rows):
    print(f"\n===== SUMMARY FOR {domain} =====")

    for row in rows:
        print(
            f"{row['record_type']:5} | "
            f"{row['host']:35} | "
            f"{row['ip']:15} | "
            f"{row['country']}"
        )


def save_json(filename, data):
    Path(filename).write_text(json.dumps(data, indent=4), encoding="utf-8")
    print(f"[+] JSON saved: {filename}")


def save_csv(filename, rows):
    if not rows:
        print("[-] No CSV data to save.")
        return

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"[+] CSV saved: {filename}")


def read_list_file(filename):
    with open(filename, "r", encoding="utf-8") as f:
        return [
            line.strip()
            for line in f
            if line.strip() and not line.startswith("#")
        ]


def main():
    parser = argparse.ArgumentParser(
        description="Advanced DNSDumpster API lookup tool"
    )

    parser.add_argument(
        "-k",
        "--api-key",
        default=os.getenv("DNSDUMPSTER_API_KEY"),
        help="DNSDumpster API key"
    )

    parser.add_argument("-d", "--domain", help="Single domain lookup")
    parser.add_argument("-D", "--domain-list", help="File containing domains")

    parser.add_argument("-b", "--banners", help="Single CIDR banner lookup")
    parser.add_argument("-B", "--banner-list", help="File containing CIDR ranges")

    parser.add_argument(
        "-p",
        "--pages",
        type=int,
        default=1,
        help="Number of pages to fetch, Plus users only"
    )

    parser.add_argument(
        "--map",
        action="store_true",
        help="Include domain map, Plus users only"
    )

    parser.add_argument("-o", "--json-output", help="Save full JSON output")
    parser.add_argument("-c", "--csv-output", help="Save host summary as CSV")

    args = parser.parse_args()

    if not args.api_key:
        parser.error("API key required. Use -k or set DNSDUMPSTER_API_KEY")

    if not any([args.domain, args.domain_list, args.banners, args.banner_list]):
        parser.error("Use -d, -D, -b, or -B")

    final_json = {}
    final_csv_rows = []

    try:
        domains = []

        if args.domain:
            domains.append(args.domain)

        if args.domain_list:
            domains.extend(read_list_file(args.domain_list))

        for domain in domains:
            results = domain_lookup(
                api_key=args.api_key,
                domain=domain,
                pages=args.pages,
                include_map=args.map
            )

            final_json[domain] = results

            rows = extract_hosts(domain, results)
            final_csv_rows.extend(rows)

            print_summary(domain, rows)

        cidrs = []

        if args.banners:
            cidrs.append(args.banners)

        if args.banner_list:
            cidrs.extend(read_list_file(args.banner_list))

        for cidr in cidrs:
            result = banner_lookup(args.api_key, cidr)
            final_json[f"banners:{cidr}"] = result
            print(json.dumps(result, indent=4))

        if args.json_output:
            save_json(args.json_output, final_json)

        if args.csv_output:
            save_csv(args.csv_output, final_csv_rows)

    except Exception as e:
        print(f"[-] Error: {e}")


if __name__ == "__main__":
    main()