import sys
import os
import time
import json
from tabulate import tabulate
from datetime import datetime

# Import z innej lokalizacji
current_dir = os.path.dirname(os.path.abspath(__file__))
target_path = os.path.abspath(os.path.join(current_dir, "../../looker_uprawnienia_wysylka"))
if target_path not in sys.path:
    sys.path.append(target_path)

import looker_uprawnienia_api_prod as api

def clear_console():
    os.system('cls' if os.name == 'nt' else 'clear')

def get_role_map():
    roles = api.sdk.all_roles(fields="id, name")
    return {str(role.id): role.name for role in roles}

def get_all_login_counts():
    query_body = api.looker_sdk.sdk.api40.models.WriteQuery(
        model="system__activity",
        view="event",
        fields=["user.id", "event.count"],
        filters={"event.name": "login"}
    )
    response = api.sdk.run_inline_query(result_format="json", body=query_body)
    data = json.loads(response)
    return {str(row.get("user.id")): row.get("event.count", 0) for row in data if row.get("user.id")}

def format_date(date_obj):
    if not date_obj:
        return "Nigdy"
    if isinstance(date_obj, str):
        try:
            dt = datetime.strptime(date_obj[:19], "%Y-%m-%dT%H:%M:%S")
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            return date_obj
    return date_obj.strftime("%Y-%m-%d %H:%M:%S")

def fetch_and_display_users():
    TARGET_ROLE = "00_viewer_0"
    
    try:
        role_map = get_role_map()
        login_counts = get_all_login_counts()
        
        users = api.sdk.all_users(fields="id, display_name, email, role_ids, credentials_google")
        sorted_users = sorted(users, key=lambda u: (u.display_name or "").lower())
        
        all_users_data = []
        new_users_data = []
        
        for u in sorted_users:
            role_names = [role_map.get(str(rid), "Unknown") for rid in (u.role_ids or [])]
            logins = login_counts.get(str(u.id), 0)
            
            google_login_date = "Nigdy"
            if u.credentials_google and u.credentials_google.logged_in_at:
                google_login_date = format_date(u.credentials_google.logged_in_at)
            
            row = [
                u.id,
                u.display_name,
                u.email,
                ", ".join(role_names) if role_names else "-",
                google_login_date,
                logins
            ]
            
            if TARGET_ROLE in role_names:
                new_users_data.append([len(new_users_data) + 1] + row)
                
            all_users_data.append([len(all_users_data) + 1] + row)

        clear_console()
        print(f"--- Aktualizacja: {datetime.now().strftime('%H:%M:%S')} ---")
        headers = ["#", "ID", "Name", "Email", "Roles", "Google Logged In At", "Logins"]

        # Tabela 1: Nowi użytkownicy (zawsze widoczna)
        print(f"\nNowi użytkownicy (rola: {TARGET_ROLE}) - Liczba: {len(new_users_data)}")
        print(tabulate(new_users_data, headers=headers, tablefmt="grid"))
            
        # Tabela 2: Wszyscy użytkownicy
        print(f"\nWszyscy użytkownicy - Całkowita liczba: {len(all_users_data)}")
        print(tabulate(all_users_data, headers=headers, tablefmt="grid"))

    except Exception as e:
        print(f"Błąd: {e}")

def main():
    INTERVAL = 300 
    while True:
        fetch_and_display_users()
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
