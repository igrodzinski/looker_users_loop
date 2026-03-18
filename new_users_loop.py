import looker_sdk
import time
from tabulate import tabulate
from datetime import datetime

sdk = looker_sdk.init40()

# Zbiór do śledzenia już widzianych ID użytkowników
seen_user_ids = set()

def send_notification(user_name):
    """Krótkie powiadomienie o nowym użytkowniku."""
    print(f"\n ALERT: Nowy użytkownik: {user_name}")

def fetch_and_display_viewers(is_first_run):
    global seen_user_ids
    print(f"\n--- Aktualizacja: {datetime.now().strftime('%H:%M:%S')} ---")
    
    TARGET_ROLE = "00_viewer_0"
    
    try:
        # Pobieranie mapy ról
        role_map = {str(r.id): r.name for r in sdk.all_roles(fields="id, name")}
        
        # Pobieranie użytkowników
        users = sdk.all_users(fields="id, display_name, email, role_ids, last_login_at, login_count")
        
        table_data = []
        current_viewers_ids = set()

        for u in users:
            role_names = [role_map.get(str(rid), "Unknown") for rid in (u.role_ids or [])]
            
            if TARGET_ROLE in role_names:
                current_viewers_ids.add(u.id)
                
                # Wykrywanie nowego użytkownika (pomiń powiadomienia przy pierwszym uruchomieniu)
                if not is_first_run and u.id not in seen_user_ids:
                    send_notification(u.display_name)

                table_data.append([
                    u.id,
                    u.display_name,
                    u.email,
                    ", ".join(role_names),
                    u.last_login_at if u.last_login_at else "Nigdy",
                    u.login_count
                ])

        # Aktualizacja zbioru widzianych użytkowników
        seen_user_ids = current_viewers_ids

        # Sortowanie i wyświetlanie tabeli
        table_data.sort(key=lambda x: (x[1] or "").lower())
        headers = ["ID", "Name", "Email", "Roles", "Last Login", "Logins"]
        print(tabulate(table_data, headers=headers, tablefmt="grid"))

    except Exception as e:
        print(f"Błąd: {e}")

def main():
    INTERVAL = 300 # 5 minut
    first_run = True
    
    while True:
        fetch_and_display_viewers(first_run)
        first_run = False
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
