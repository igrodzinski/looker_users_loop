import looker_sdk
import time
from tabulate import tabulate
from datetime import datetime

sdk = looker_sdk.init40()

def get_role_map():
    """Pobiera wszystkie role i tworzy słownik {id: nazwa}."""
    roles = sdk.all_roles(fields="id, name")
    return {str(role.id): role.name for role in roles}

def fetch_and_display_users():
    print(f"\n--- Aktualizacja: {datetime.now().strftime('%H:%M:%S')} ---")
    
    try:
        role_map = get_role_map()
        users = sdk.all_users(fields="id, display_name, email, role_ids, last_login_at, login_count")
        
        # Sortowanie alfabetyczne
        sorted_users = sorted(users, key=lambda u: (u.display_name or "").lower())
        
        table_data = []
        for u in sorted_users:
            # Mapowanie ID ról na ich nazwy
            role_names = [role_map.get(str(rid), "Unknown") for rid in (u.role_ids or [])]
            
            table_data.append([
                u.id,
                u.display_name,
                u.email,
                ", ".join(role_names) if role_names else "-",
                u.last_login_at if u.last_login_at else "Nigdy",
                u.login_count
            ])

        headers = ["ID", "Name", "Email", "Roles", "Last Login", "Logins"]
        print(tabulate(table_data, headers=headers, tablefmt="grid"))

    except Exception as e:
        print(f"Błąd: {e}")

def main():
    INTERVAL = 300 # 5 minut
    while True:
        fetch_and_display_users()
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
