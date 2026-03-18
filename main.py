import sys
import os
import time
import json
import looker_sdk
from looker_sdk import models40 as models
from tabulate import tabulate
from datetime import datetime

# Import z innej lokalizacji
current_dir = os.path.dirname(os.path.abspath(__file__))
target_path = os.path.abspath(os.path.join(current_dir, "../../looker_uprawnienia_wysylka"))
if target_path not in sys.path:
    sys.path.append(target_path)

import looker_uprawnienia_api_prod

sdk = looker_sdk.init40()

def get_role_map():
    roles = sdk.all_roles(fields="id, name")
    return {str(role.id): role.name for role in roles}

def get_all_login_counts():
    query_body = models.WriteQuery(
        model="system__activity",
        view="event",
        fields=["user.id", "event.count"],
        filters={"event.name": "login"}
    )
    response = sdk.run_inline_query(result_format="json", body=query_body)
    data = json.loads(response)
    return {str(row.get("user.id")): row.get("event.count", 0) for row in data if row.get("user.id")}

def format_date(date_obj):
    """Formatuje datę do postaci YYYY-MM-DD HH:MM:SS."""
    if not date_obj:
        return "Nigdy"
    
    # Jeśli SDK zwraca string (ISO 8601), ucinamy mikrosekundy i strefę czasową
    if isinstance(date_obj, str):
        try:
            dt = datetime.strptime(date_obj[:19], "%Y-%m-%dT%H:%M:%S")
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            return date_obj # Fallback w razie nieznanego formatu
            
    # Jeśli SDK zwraca obiekt datetime
    return date_obj.strftime("%Y-%m-%d %H:%M:%S")

def fetch_and_display_users():
    try:
        role_map = get_role_map()
        login_counts = get_all_login_counts()
        
        users = sdk.all_users(fields="id, display_name, email, role_ids, credentials_google")
        sorted_users = sorted(users, key=lambda u: (u.display_name or "").lower())
        
        print(f"\n--- Aktualizacja: {datetime.now().strftime('%H:%M:%S')} ---")
        print(f"Całkowita liczba użytkowników: {len(sorted_users)}")
        
        table_data = []
        for index, u in enumerate(sorted_users, start=1):
            role_names = [role_map.get(str(rid), "Unknown") for rid in (u.role_ids or [])]
            logins = login_counts.get(str(u.id), 0)
            
            # Pobranie i sformatowanie daty z obiektu credentials_google
            google_login_date = "Nigdy"
            if u.credentials_google and u.credentials_google.logged_in_at:
                google_login_date = format_date(u.credentials_google.logged_in_at)
            
            table_data.append([
                index,
                u.id,
                u.display_name,
                u.email,
                ", ".join(role_names) if role_names else "-",
                google_login_date,
                logins
            ])

        headers = ["#", "ID", "Name", "Email", "Roles", "Google Logged In At", "Logins"]
        print(tabulate(table_data, headers=headers, tablefmt="grid"))

    except Exception as e:
        print(f"Błąd: {e}")

def main():
    INTERVAL = 300 
    while True:
        fetch_and_display_users()
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
