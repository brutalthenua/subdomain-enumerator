# subdomain-enumerator
A Python-based subdomain enumeration tool for discovering subdomains using passive reconnaissance techniques.
# Advanced DNSDumpster API Lookup Tool

A Python command-line tool for performing DNSDumpster API lookups. It supports single and multiple domain lookups, CIDR banner lookups, JSON export, and CSV export using the official DNSDumpster API.

---

## Features

- Single domain lookup
- Multiple domain lookup from a file
- Single CIDR banner lookup
- Multiple CIDR banner lookup from a file
- Export full API response to JSON
- Export host summary to CSV
- Read API key from command line or environment variable
- Pagination support (DNSDumpster Plus)
- Domain map support (DNSDumpster Plus)
- Built-in rate-limit delay between requests

---

## Requirements

- Python 3.8+
- requests

Install:

```bash
python3 -m venv venv
source venv/bin/activate
pip install requests
```

---

## API Key

### Option 1

```bash
python3 dnsdumpster_tool.py -k YOUR_API_KEY -d example.com
```

### Option 2 (Recommended)

```bash
export DNSDUMPSTER_API_KEY="YOUR_API_KEY"
```

Then:

```bash
python3 dnsdumpster_tool.py -d example.com
```

---

## Usage

### Single Domain

```bash
python3 dnsdumpster_tool.py -d example.com
```

### Multiple Domains

Create `domains.txt`

```text
example.com
google.com
github.com
```

Run:

```bash
python3 dnsdumpster_tool.py -D domains.txt
```

### Single CIDR Banner Lookup

```bash
python3 dnsdumpster_tool.py -b 192.168.1.0/24
```

### Multiple CIDRs

Create `cidrs.txt`

```text
192.168.1.0/24
10.10.10.0/24
```

Run:

```bash
python3 dnsdumpster_tool.py -B cidrs.txt
```

### Save JSON

```bash
python3 dnsdumpster_tool.py -d example.com -o results.json
```

### Save CSV

```bash
python3 dnsdumpster_tool.py -d example.com -c hosts.csv
```

### Save Both

```bash
python3 dnsdumpster_tool.py -d example.com -o results.json -c hosts.csv
```

### Multiple Pages (Plus)

```bash
python3 dnsdumpster_tool.py -d example.com -p 3
```

### Include Domain Map (Plus)

```bash
python3 dnsdumpster_tool.py -d example.com --map
```

---

## Command Options

| Option | Description |
|--------|-------------|
| `-k, --api-key` | DNSDumpster API key |
| `-d, --domain` | Single domain lookup |
| `-D, --domain-list` | File containing domains |
| `-b, --banners` | Single CIDR lookup |
| `-B, --banner-list` | File containing CIDRs |
| `-p, --pages` | Number of pages (Plus only) |
| `--map` | Include domain map (Plus only) |
| `-o, --json-output` | Save JSON output |
| `-c, --csv-output` | Save CSV output |

---

## Example Output

```text
[+] Checking example.com page 1

===== SUMMARY FOR example.com =====

A     | www.example.com         | 93.184.216.34 | US
MX    | mail.example.com        | 93.184.216.35 | US
NS    | ns1.example.com         | 93.184.216.36 | US
```

---

## Example Project Structure

```text
DNSDumpster-Tool/
│
├── dnsdumpster_tool.py
├── README.md
├── domains.txt
├── cidrs.txt
├── output.json
└── hosts.csv
```

---

## License

MIT License

---

## Disclaimer

This project is intended only for educational purposes and authorized security assessments. Always obtain permission before testing domains or networks that you do not own.
