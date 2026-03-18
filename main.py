import sys
import os
import time
import looker_sdk
from tabulate import tabulate
from datetime import datetime

# Import z zewnętrznej lokalizacji
current_dir = os.path.dirname(os.path.abspath(__file__))
target_path = os.path.abspath(os.path.join(current_dir, "../../looker_uprawnienia_wysylka"))
if target_path not in sys.path:
    sys.path.append(target_path)

import looker_uprawnienia_api_prod

sdk = looker_sdk.init40()
seen_user_ids = set()

def get_stats(user_id):
    """Liczy sesje użytkownika."""
    sessions = sdk.search_sessions(user_id=user_id)
    return len(sessions)

def fetch_and_display_viewers(is_first_run):
    global seen_user_ids
    TARGET_ROLE = "00_viewer_0"
    
    try:
        # Mapowanie ról
        role_map = {str(r.id): r.name for r in sdk.all_roles(fields="id, name")}
        
        # Pobranie użytkowników (last_login_at zamiast last_login)
        users = sdk.all_users(fields="id, display_name, email, role_ids, last_login_at")
        
        filtered_data = []
        for u in users:
            role_names = [role_map.get(str(rid), "Unknown") for rid in (u.role_ids or [])]
            
            if TARGET_ROLE in role_names:
                # Powiadomienie o nowym userze
                if not is_first_run and u.id not in seen_user_ids:
                    print(f"!!! NOWY UŻYTKOWNIK: {u.display_name} ({u.email})")
                
                login_count = get_stats(u.id)
                
                filtered_data.append({
                    "id": u.id,
                    "name": u.display_name,
                    "email": u.email,
                    "roles": ", ".join(role_names),
                    "last_login": u.last_login_at if u.last_login_at else "Nigdy",
                    "logins": login_count
                })

        # Aktualizacja bazy widocznych ID
        current_ids = {user["id"] for user in filtered_data}
        seen_user_ids = current_ids

        # Sortowanie alfabetyczne
        filtered_data.sort(key=lambda x: (x["name"] or "").lower())

        # Nagłówek i Licznik
        print(f"\n--- Aktualizacja: {datetime.now().strftime('%H:%M:%S')} ---")
        print(f"Znaleziono użytkowników z rolą '{TARGET_ROLE}': {len(filtered_data)}")

        # Przygotowanie tabeli z numeracją
        table_rows = []
        for idx, user in enumerate(filtered_data, start=1):
            table_rows.append([
                idx, 
                user["id"], 
                user["name"], 
                user["email"], 
                user["roles"], 
                user["last_login"], 
                user["logins"]
            ])

        headers = ["#", "ID", "Name", "Email", "Roles", "Last Login", "Logins Count"]
        print(tabulate(table_rows, headers=headers, tablefmt="grid"))

    except Exception as e:
        print(f"Błąd: {e}")

def main():
    INTERVAL = 300 
    first_run = True
    while True:
        fetch_and_display_viewers(first_run)
        first_run = False
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
