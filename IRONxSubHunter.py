#!/usr/bin/env python3

import subprocess
import requests
import argparse
import socket
import dns.resolver
import os

def print_logo():
    logo = f"""
    \033[1;36m
            █████ ███████████      ███████    ██████   █████                    █████████  ███████████ ██████████ ██████████ █████      
            ░░███ ░░███░░░░░███   ███░░░░░███ ░░██████ ░░███                    ███░░░░░███░█░░░███░░░█░░███░░░░░█░░███░░░░░█░░███       
             ░███  ░███    ░███  ███     ░░███ ░███░███ ░███     █████ █████   ░███    ░░░ ░   ░███  ░  ░███  █ ░  ░███  █ ░  ░███       
             ░███  ░██████████  ░███      ░███ ░███░░███░███    ░░███ ░░███    ░░█████████     ░███     ░██████    ░██████    ░███       
             ░███  ░███░░░░░███ ░███      ░███ ░███ ░░██████     ░░░█████░      ░░░░░░░░███    ░███     ░███░░█    ░███░░█    ░███       
             ░███  ░███    ░███ ░░███     ███  ░███  ░░█████      ███░░░███     ███    ░███    ░███     ░███ ░   █ ░███ ░   █ ░███      █
             █████ █████   █████ ░░░███████░   █████  ░░█████    █████ █████   ░░█████████     █████    ██████████ ██████████ ███████████
            ░░░░░ ░░░░░   ░░░░░    ░░░░░░░    ░░░░░    ░░░░░    ░░░░░ ░░░░░     ░░░░░░░░░     ░░░░░    ░░░░░░░░░░ ░░░░░░░░░░ ░░░░░░░░░░░ 
                                                                                                                                                                                                                                            
\033[0m
\033[1;32m
                                                                       Created by 
                                                                  E4H    <=>   IRON STEEL
\033[0m
"""
    print(logo)


def get_domain_info(domain):
    print(f"\033[1;36m[+] Resolving domain info for:\033[0m \033[1;35m{domain}\033[0m")
    try:
        ip = socket.gethostbyname(domain)
        print(f"\033[1;32m[+] IP Address:\033[0m {ip}")
    except Exception as e:
        print(f"\033[1;31m[IP resolution error]\033[0m {e}")

    try:
        answers = dns.resolver.resolve(domain, 'A')
        print(f"\033[1;34m[+] A Records:\033[0m")
        for rdata in answers:
            print(f"    {rdata.address}")
    except Exception as e:
        print(f"\033[1;31m[DNS A record error]\033[0m {e}")

    try:
        answers = dns.resolver.resolve(domain, 'NS')
        print(f"\033[1;34m[+] NS Records:\033[0m")
        for rdata in answers:
            print(f"    {rdata.target}")
    except Exception as e:
        print(f"\033[1;31m[DNS NS record error]\033[0m {e}")

def run_subfinder(domain):
    try:
        output = subprocess.check_output(["subfinder", "-d", domain, "-silent"])
        return output.decode().splitlines()
    except Exception as e:
        print(f"\033[1;31m[subfinder error]\033[0m {e}")
        return []

def run_assetfinder(domain):
    try:
        output = subprocess.check_output(["assetfinder", "--subs-only", domain])
        return output.decode().splitlines()
    except Exception as e:
        print(f"\033[1;31m[assetfinder error]\033[0m {e}")
        return []

def run_amass(domain):
    try:
        output = subprocess.check_output(["amass", "enum", "-passive", "-d", domain])
        return output.decode().splitlines()
    except Exception as e:
        print(f"\033[1;31m[amass error]\033[0m {e}")
        return []

def get_crtsh(domain):
    try:
        url = f"https://crt.sh/?q={domain}&output=json"
        response = requests.get(url, timeout=10)
        data = response.json()
        subdomains = set()
        for entry in data:
            name = entry.get("name_value", "")
            for sub in name.split("\n"):
                if domain in sub:
                    subdomains.add(sub.strip())
        return list(subdomains)
    except Exception as e:
        print(f"\033[1;31m[crt.sh error]\033[0m {e}")
        return []

def run_httpx(input_file, output_file):
    try:
        output = subprocess.check_output([
            "httpx", "-l", input_file,
            "-status-code", "-title", "-tech-detect", "-silent"
        ])
        with open(output_file, "w") as f:
            f.write(output.decode())
        print(f"\033[1;34m[+] HTTPX scan saved to {output_file}\033[0m")
    except Exception as e:
        print(f"\033[1;31m[httpx error]\033[0m {e}")

def extract_valid_subdomains(scan_file, valid_file):
    try:
        with open(scan_file, "r") as f:
            lines = f.readlines()
        valid_domains = [line.split()[0] for line in lines if line.startswith("http")]
        with open(valid_file, "w") as f:
            for domain in valid_domains:
                f.write(domain + "\n")
        print(f"\033[1;36m[+] Valid subdomains saved to {valid_file}\033[0m")
    except Exception as e:
        print(f"\033[1;31m[valid extraction error]\033[0m {e}")

def main():
    parser = argparse.ArgumentParser(
        description="IRONxSubHunter - Advanced Subdomain Aggregator & Scanner",
        usage="IRONxSubHunter -d <domain> [-s , -sc , --scan] [--output , -o <filename>]"
    )
    parser.add_argument("-d", "--domain", required=True, help="Target domain")
    parser.add_argument("--scan","-s","-sc",action="store_true", help="Run HTTPX scan after enumeration")
    parser.add_argument("--output","-o", help="Custom output filename")
    args = parser.parse_args()

    print_logo()
    get_domain_info(args.domain)
    print(f"\033[1;33m[IRONxSubHunter] Hunting subdomains for:\033[0m \033[1;35m{args.domain}\033[0m")

    subs = []
    subs += run_subfinder(args.domain)
    subs += run_assetfinder(args.domain)
    subs += run_amass(args.domain)
    subs += get_crtsh(args.domain)

    output_file = args.output if args.output else f"{args.domain}_IRONxSubHunter.txt"
    with open(output_file, "w") as f:
        for sub in sorted(set(subs)):
            f.write(sub + "\n")
    print(f"\033[1;32m[+] Saved {len(subs)} subdomains to {output_file}\033[0m")

    if args.scan:
        scan_output = output_file.replace(".txt", "_httpx.txt")
        run_httpx(output_file, scan_output)

        valid_output = output_file.replace(".txt", "_valid.txt")
        extract_valid_subdomains(scan_output, valid_output)

if __name__ == "__main__":
    main()
