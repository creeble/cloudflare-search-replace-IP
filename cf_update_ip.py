import sys
import argparse
from cloudflare import Cloudflare

# CLOUDFLARE_API_TOKEN=bla; export CLOUDFLARE_API_TOKEN (or just run all on cmd line)

def update_cloudflare_ips(old_ip, new_ip, dry_run=False, interactive=False):
    # The client automatically looks for the CLOUDFLARE_API_TOKEN environment variable
    client = Cloudflare()

    if dry_run:
        print("--- DRY RUN MODE ENABLED: No changes will be saved ---")

    try:
        # 1. Fetch all zones (paginated list)
        zones = client.zones.list()
    except Exception as e:
        sys.exit(f"Failed to fetch zones: {e}")

    for zone in zones:
        zone_id = zone.id
        zone_name = zone.name
        print(f"{zone_name}...")
        
        try:
            # 2. List DNS records for the zone
            # Note: We filter by content to minimize API overhead
            dns_records = client.dns.records.list(zone_id=zone_id)
        except Exception as e:
            print(f"Could not fetch records for {zone_name}: {e}")
            continue

        for record in dns_records:
            # Check if record is A or AAAA and matches our target IP
            if record.type in ['A', 'AAAA'] and record.content == old_ip:
                if interactive:
                    answer = input(f"{zone_name} {record.type} | {record.name} {old_ip} - Change? (y/n): ").strip().lower()
                    if answer != 'y':
                        continue

                log_msg = f"[{zone_name}] {record.type} | {record.name}: {old_ip} -> {new_ip}"
                
                if dry_run:
                    print(f"WOULD UPDATE: {log_msg}")
                else:
                    try:
                        # 3. Perform the update
                        client.dns.records.update(
                            dns_record_id=record.id,
                            zone_id=zone_id,
                            content=new_ip,
                            name=record.name,
                            type=record.type,
                            proxied=record.proxied
                        )
                        print(f"UPDATED: {log_msg}")
                    except Exception as e:
                        print(f"FAILED to update {record.name}: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Batch update Cloudflare A/AAAA records (v3 SDK).")
    parser.add_argument("old_ip", help="The IP address to find and replace")
    parser.add_argument("new_ip", help="The new IP address to set")
    parser.add_argument("-n", "--dry-run", action="store_true", 
                        help="Perform a trial run without making changes")
    parser.add_argument("-i", "--interactive", action="store_true", help="interactive mode: ask before changing")

    args = parser.parse_args()

    update_cloudflare_ips(args.old_ip, args.new_ip, dry_run=args.dry_run, interactive=args.interactive)
