import subprocess
import re

def start(code):
    try:
        # Run the macOS airport command to get a list of Wi-Fi networks
        r = subprocess.run(["/System/Library/PrivateFrameworks/Apple80211.framework/Versions/A/Resources/airport", "-s"], capture_output=True, text=True, check=True).stdout
        lines = r.split('\n')

        networks = []

        # Skip the header line
        for line in lines[1:]:
            if line.strip():
                parts = line.split()

                # Find the index of the RSSI field, which is a number with a negative sign
                rssi = None
                for part in parts:
                    if part.startswith('-') and part[1:].isdigit():
                        rssi = int(part)
                        break

                if rssi is not None:
                    # Find the security type
                    security_match = re.search(r'(WPA|WPA2|WEP|OPEN)', line, re.IGNORECASE)
                    security = security_match.group(0) if security_match else "UNKNOWN"

                    # Find the SSID
                    # The SSID is usually the first part of the line
                    ssid_and_bss_part = line[:line.find(str(rssi))].strip()
                    ssid_parts = ssid_and_bss_part.split()
                    ssid = " ".join(ssid_parts)

                    # Store as a tuple (RSSI, SSID, Security) to enable sorting
                    networks.append((rssi, ssid, security))

        # Sort the networks by RSSI in descending order (from strongest to weakest)
        networks.sort(key=lambda x: x[0], reverse=True)

        ssids = [net[1] for net in networks]
        security_types = [net[2] for net in networks]
        rssi_list = [net[0] for net in networks]

    except FileNotFoundError:
        print("The 'airport' utility was not found. This script is for macOS.")
        return [[], [], []]
    except subprocess.CalledProcessError as e:
        print(f"Error running airport command: {e}")
        return [[], [], []]

    if code == 0:
        print("SSIDs:", ssids)
        print("Security Types:", security_types)
        print("RSSIs:", rssi_list)
    else:
        return [ssids, security_types, rssi_list]
