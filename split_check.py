import requests
import json
import time

def deep_scan_sbc_to_et():
    url = "https://irctc32.p.rapidapi.com/fetchAvailability.php"
    
    # Configuration
    train_no = "12627"
    source = "SBC"
    dest = "ET"
    date = "08-05-2026"
    
    # We will test the direct route + 2 most likely split points
    # BSL (Bhusaval) is the best split point for this route
    test_routes = [
        {"from": "SBC", "to": "ET", "label": "DIRECT"},
        {"from": "SBC", "to": "BSL", "label": "SPLIT Part 1"},
        {"from": "BSL", "to": "ET", "label": "SPLIT Part 2"}
    ]
    
    classes = ["SL", "3A", "3E"]
    
    headers = {
        "content-type": "application/x-www-form-urlencoded",
        "x-rapidapi-key": "1f804b1dffmsh18c500d3549cf8fp1804f7jsn21368335141b",
        "x-rapidapi-host": "irctc32.p.rapidapi.com"
    }

    print(f"--- DEEP SCAN: 12627 | SBC to ET | {date} ---")

    for route in test_routes:
        print(f"\nChecking {route['label']}: {route['from']} to {route['to']}")
        
        for cls in classes:
            payload = {
                "trainNo": train_no,
                "sourceStationCode": route['from'],
                "destinationStationCode": route['to'],
                "dateOfJourney": date,
                "travelClass": cls,
                "quota": "GN"
            }

            try:
                # Increased timeout to 20s as IRCTC servers can be slow
                response = requests.post(url, data=payload, headers=headers, timeout=20)
                
                # If we get a 200 OK
                if response.status_code == 200:
                    text = response.text.strip()
                    # Final attempt at manual JSON repair if it's broken
                    if not text.endswith("}"): text += '}]}}'
                    
                    data = json.loads(text)
                    avail = data.get("availability", {}).get("data", {}).get("availability", [])
                    
                    if avail:
                        status = avail[0].get("status", "Unknown")
                        print(f"  [{cls}]: {status}")
                    else:
                        # Print the actual error from the API
                        msg = data.get("availability", {}).get("data", {}).get("errorMessage", "Unknown API Error")
                        print(f"  [{cls}]: {msg}")
                else:
                    print(f"  [{cls}]: HTTP Error {response.status_code}")

            except Exception as e:
                print(f"  [{cls}]: Connection issue ({str(e)[:50]})")
            
            time.sleep(1) # Delay to be safe

if __name__ == "__main__":
    deep_scan_sbc_to_et()