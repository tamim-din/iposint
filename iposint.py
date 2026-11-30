#!/usr/bin/env python3
"""
IP OSINT Tool Pro - Educational Purpose Only
Enhanced: Colorful UI, DCFBD ASCII Banner, Ghost/Azrael Art
"""

import requests
import socket
import json
import sys
import dns.resolver
import whois
import time
from datetime import datetime
from colorama import Fore, Back, Style, init

init(autoreset=True)

# ═══════════════════════════════════════════════════
#  DCFBD GHOST TRACKER BANNER
# ═══════════════════════════════════════════════════

def print_banner():
    """Print colorful DCFBD Ghost Tracker banner"""
    
    # DCFBD Logo (Big ASCII)
    dcfbd_logo = f"""
{Fore.RED}██████╗  ██████╗███████╗██████╗ ██████╗ 
{Fore.RED}██╔══██╗██╔════╝██╔════╝██╔══██╗██╔══██╗
{Fore.YELLOW}██║  ██║██║     █████╗  ██████╔╝██║  ██║
{Fore.YELLOW}██║  ██║██║     ██╔══╝  ██╔══██╗██║  ██║
{Fore.MAGENTA}██████╔╝╚██████╗██║     ██████╔╝██████╔╝
{Fore.MAGENTA}╚═════╝  ╚═════╝╚═╝     ╚═════╝ ╚═════╝ 
{Style.RESET_ALL}"""
    
    # Ghost / Azrael ASCII Art
    ghost_art = f"""
{Fore.CYAN}              ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
{Fore.CYAN}           ▄███████████████████████▄
{Fore.CYAN}         ▄███████████████████████████▄
{Fore.CYAN}        ███████████████████████████████
{Fore.CYAN}       ████████▀▀▀▀▀▀▀▀▀▀▀▀▀▀████████
{Fore.BLUE}      ████████  {Fore.WHITE}███  {Fore.BLUE}███  {Fore.WHITE}███  {Fore.BLUE}████████
{Fore.BLUE}      ████████  {Fore.RED}█▀█  {Fore.BLUE}█▀█  {Fore.RED}█▀█  {Fore.BLUE}████████
{Fore.BLUE}      ████████  {Fore.RED}▀ ▀  {Fore.BLUE}▀ ▀  {Fore.RED}▀ ▀  {Fore.BLUE}████████
{Fore.CYAN}       ████████▄▄▄▄▄▄▄▄▄▄▄▄▄▄████████
{Fore.CYAN}        ███████████████████████████████
{Fore.MAGENTA}         ▀███████████████████████████▀
{Fore.MAGENTA}           ▀███████████████████████▀
{Fore.MAGENTA}              ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀
{Fore.RED}         ╔═══════════════════════════════╗
{Fore.RED}         ║  {Fore.WHITE}☠  G H O S T   T R A C K E R  {Fore.RED}☠ ║
{Fore.RED}         ╚═══════════════════════════════╝
{Style.RESET_ALL}"""
    
    print(dcfbd_logo)
    print(ghost_art)
    print(f"{Fore.GREEN}  ══════════════════════════════════════════════════════")
    print(f"{Fore.GREEN}     {Fore.YELLOW}⚡ DCFBD IP OSINT RECON TOOL v1.0 {Fore.GREEN}⚡")
    print(f"{Fore.GREEN}     {Fore.CYAN}Device Name | Google Maps | Risk | Ports")
    print(f"{Fore.GREEN}  ══════════════════════════════════════════════════════{Style.RESET_ALL}\n")


def section(title, color=Fore.CYAN):
    """Print a styled section header"""
    line = "─" * 52
    print(f"\n{color}┌{line}┐")
    print(f"{color}│  {Fore.WHITE}{title:<48}{color}  │")
    print(f"{color}└{line}┘{Style.RESET_ALL}")


def field(label, value, value_color=Fore.WHITE):
    """Print a styled field"""
    print(f"  {Fore.YELLOW}▸ {Fore.CYAN}{label:<12}{Fore.WHITE}: {value_color}{value}{Style.RESET_ALL}")


def loading(msg):
    """Simple loading animation"""
    print(f"{Fore.YELLOW}[*] {msg}", end="", flush=True)
    for _ in range(3):
        time.sleep(0.15)
        print(f"{Fore.YELLOW}.", end="", flush=True)
    print(f" {Fore.GREEN}✓{Style.RESET_ALL}")


# ═══════════════════════════════════════════════════
#  CORE FUNCTIONS
# ═══════════════════════════════════════════════════

def validate_ip(ip):
    try:
        socket.inet_aton(ip) if '.' in ip else socket.inet_pton(socket.AF_INET6, ip)
        return True
    except socket.error:
        return False


def get_ip_info(ip):
    loading("Fetching geolocation & network info")
    try:
        fields = ("status,message,continent,country,countryCode,region,regionName,"
                  "city,zip,lat,lon,timezone,isp,org,as,asname,reverse,mobile,"
                  "proxy,hosting,query")
        r = requests.get(f"http://ip-api.com/json/{ip}?fields={fields}", timeout=10)
        data = r.json()
        if data.get("status") == "success":
            return data
        print(f"{Fore.RED}[!] API Error: {data.get('message')}{Style.RESET_ALL}")
        return None
    except Exception as e:
        print(f"{Fore.RED}[!] Error: {e}{Style.RESET_ALL}")
        return None


def get_device_name(ip):
    loading("Resolving device name (Reverse DNS)")
    try:
        hostname, _, _ = socket.gethostbyaddr(ip)
        if hostname:
            return hostname
    except:
        pass
    try:
        rev = ip.split('.')[::-1]
        query = ".".join(rev) + ".in-addr.arpa"
        answers = dns.resolver.resolve(query, 'PTR')
        return str(answers[0])
    except:
        return "No PTR record found"


def get_whois(ip):
    loading("Performing WHOIS lookup")
    try:
        w = whois.whois(ip)
        return {
            "Netname": w.get("netname"),
            "Org": w.get("org"),
            "Country": w.get("country"),
            "Created": str(w.get("creation_date")),
            "Abuse": w.get("abuse_mailbox") or w.get("emails"),
        }
    except Exception as e:
        return {"Error": str(e)}


def port_scan(ip, ports=None):
    if ports is None:
        ports = [
            20, 21, 22, 23, 25, 53, 67, 68, 69, 80, 110, 111, 123, 135, 137,
            138, 139, 143, 161, 162, 389, 443, 445, 465, 514, 515, 587, 631,
            636, 993, 995, 1080, 1433, 1521, 1723, 2049, 2082, 2083, 2181,
            3306, 3389, 5432, 5900, 5984, 6379, 8080, 8443, 8888, 9200,
            9300, 11211, 27017
        ]
    print(f"{Fore.YELLOW}[*] Scanning {len(ports)} common ports", end="", flush=True)
    open_ports = []
    for i, port in enumerate(ports):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.5)
            if s.connect_ex((ip, port)) == 0:
                try:
                    service = socket.getservbyport(port)
                except:
                    service = "unknown"
                open_ports.append((port, service))
            s.close()
        except:
            pass
        if (i + 1) % 10 == 0:
            print(f"{Fore.YELLOW}.", end="", flush=True)
    print(f" {Fore.GREEN}✓{Style.RESET_ALL}")
    return open_ports


def generate_google_maps_link(lat, lon):
    if lat and lon:
        return f"https://www.google.com/maps?q={lat},{lon}"
    return "N/A"


def calculate_risk_score(geo):
    score = 0
    if geo.get('proxy'): score += 40
    if geo.get('hosting'): score += 30
    if geo.get('mobile'): score += 10
    return min(score, 100)


def risk_bar(score):
    """Visual risk bar"""
    filled = int(score / 10)
    empty = 10 - filled
    if score > 60:
        color = Fore.RED
        label = "HIGH"
    elif score > 30:
        color = Fore.YELLOW
        label = "MEDIUM"
    else:
        color = Fore.GREEN
        label = "LOW"
    bar = f"{color}{'█' * filled}{Fore.WHITE}{'░' * empty}{Style.RESET_ALL}"
    return f"{bar} {color}{score}/100 [{label}]{Style.RESET_ALL}"


# ═══════════════════════════════════════════════════
#  OUTPUT FORMATTING
# ═══════════════════════════════════════════════════

def format_output(ip, geo, device_name, whois_data, ports):
    print(f"\n{Fore.MAGENTA}╔{'═' * 58}╗")
    print(f"{Fore.MAGENTA}║  {Fore.WHITE}🎯 RECON REPORT  {Fore.CYAN}▸  {Fore.YELLOW}{ip:<30}{Fore.MAGENTA}║")
    print(f"{Fore.MAGENTA}║  {Fore.CYAN}🕒 {datetime.now().strftime('%Y-%m-%d %H:%M:%S'):<47}{Fore.MAGENTA}║")
    print(f"{Fore.MAGENTA}╚{'═' * 58}╝{Style.RESET_ALL}")

    if geo:
        # Device Name
        section("👻  DEVICE / HOSTNAME", Fore.MAGENTA)
        dn_color = Fore.GREEN if device_name != "No PTR record found" else Fore.RED
        field("Reverse DNS", device_name, dn_color)

        # Geolocation
        section("🌍  GEOLOCATION", Fore.CYAN)
        field("Country", f"{geo.get('country')} ({geo.get('countryCode')})")
        field("Region", geo.get('regionName'))
        field("City", geo.get('city'))
        field("Zip", geo.get('zip'))
        field("Latitude", geo.get('lat'))
        field("Longitude", geo.get('lon'))
        field("Timezone", geo.get('timezone'))
        
        maps = generate_google_maps_link(geo.get('lat'), geo.get('lon'))
        print(f"  {Fore.YELLOW}▸ {Fore.CYAN}{'Google Maps':<12}{Fore.WHITE}: {Fore.BLUE}{maps}{Style.RESET_ALL}")

        # Network
        section("📡  NETWORK / ASN", Fore.BLUE)
        field("ISP", geo.get('isp'))
        field("Org", geo.get('org'))
        field("ASN", geo.get('as'))
        field("AS Name", geo.get('asname'))
        field("Connection", "Mobile" if geo.get('mobile') else "Fixed/Wired")

        # Risk
        section("⚠️   RISK ASSESSMENT", Fore.RED)
        proxy_color = Fore.RED if geo.get('proxy') else Fore.GREEN
        host_color = Fore.RED if geo.get('hosting') else Fore.GREEN
        field("Proxy/VPN", geo.get('proxy'), proxy_color)
        field("Hosting/DC", geo.get('hosting'), host_color)
        field("Mobile", geo.get('mobile'))
        print(f"  {Fore.YELLOW}▸ {Fore.CYAN}{'Risk Score':<12}{Fore.WHITE}: {risk_bar(calculate_risk_score(geo))}")

    # WHOIS
    if whois_data and "Error" not in whois_data:
        section("📋  WHOIS", Fore.YELLOW)
        for k, v in whois_data.items():
            if v:
                field(k, v)

    # Ports
    section("🔓  OPEN PORTS", Fore.GREEN)
    if ports:
        print(f"  {Fore.GREEN}✓ {len(ports)} open port(s) found:{Style.RESET_ALL}")
        for p, s in ports:
            print(f"    {Fore.GREEN}▸{Fore.WHITE} {p}/tcp {Fore.CYAN}→{Fore.GREEN} {s}{Style.RESET_ALL}")
    else:
        print(f"  {Fore.RED}✗ No open ports found in common range{Style.RESET_ALL}")

    print(f"\n{Fore.MAGENTA}╔{'═' * 58}╗")
    print(f"{Fore.MAGENTA}║  {Fore.GREEN}✔ SCAN COMPLETE  {Fore.WHITE}—  {Fore.CYAN}Ghost has spoken  {Fore.RED}☠{Fore.MAGENTA}       ║")
    print(f"{Fore.MAGENTA}╚{'═' * 58}╝{Style.RESET_ALL}\n")


def save_json(ip, geo, device_name, whois_data, ports, filename=None):
    if not filename:
        filename = f"osint_{ip.replace(':','_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    maps = generate_google_maps_link(geo.get('lat'), geo.get('lon')) if geo else "N/A"
    report = {
        "target_ip": ip,
        "timestamp": datetime.now().isoformat(),
        "device_name": device_name,
        "google_maps_link": maps,
        "risk_score": calculate_risk_score(geo) if geo else 0,
        "geolocation": geo,
        "whois": whois_data,
        "open_ports": [{"port": p, "service": s} for p, s in ports],
    }
    with open(filename, "w") as f:
        json.dump(report, f, indent=2, default=str)
    print(f"{Fore.GREEN}[+] 📁 Report saved → {Fore.CYAN}{filename}{Style.RESET_ALL}")


# ═══════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════

def main():
    print_banner()
    if len(sys.argv) < 2:
        print(f"{Fore.YELLOW}  Usage: python {sys.argv[0]} {Fore.CYAN}<IP_ADDRESS>")
        print(f"{Fore.YELLOW}  Example: python {sys.argv[0]} {Fore.CYAN}8.8.8.8{Style.RESET_ALL}")
        sys.exit(1)

    ip = sys.argv[1].strip()
    if not validate_ip(ip):
        print(f"{Fore.RED}  [!] Invalid IP address: {ip}{Style.RESET_ALL}")
        sys.exit(1)

    print(f"{Fore.CYAN}  🎯 Target  : {Fore.YELLOW}{ip}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}  🔍 Status  : {Fore.GREEN}Initializing ghost protocol...{Style.RESET_ALL}\n")

    geo = get_ip_info(ip)
    device_name = get_device_name(ip)
    whois_data = get_whois(ip)
    ports = port_scan(ip)

    format_output(ip, geo, device_name, whois_data, ports)
    save_json(ip, geo, device_name, whois_data, ports)


if __name__ == "__main__":
    main()