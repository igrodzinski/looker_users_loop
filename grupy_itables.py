import sys
import os
import time
import pandas as pd
from datetime import datetime
from IPython.display import clear_output
from itables import show

# Import z innej lokalizacji (obsługa zarówno skryptu .py jak i Jupytera)
current_dir = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
target_path = os.path.abspath(os.path.join(current_dir, "../../looker_uprawnienia_wysylka"))

if target_path not in sys.path:
    sys.path.append(target_path)

import looker_uprawnienia_api_prod as api

def fetch_and_display_groups():
    try:
        # Pobieranie i filtrowanie
        groups = api.sdk.all_groups(fields="id, name, user_count")
        target_groups = [g for g in groups if g.name and g.name.startswith("4")]
        target_groups.sort(key=lambda x: x.name.lower())
        
        # Przygotowanie danych
        table_data = []
        for index, g in enumerate(target_groups, start=1):
            table_data.append([
                index,
                g.id,
                g.name,
                g.user_count if g.user_count is not None else 0
            ])

        headers = ["#", "ID grupy", "Nazwa grupy", "Ilość użytkowników"]
        df = pd.DataFrame(table_data, columns=headers)

        # Czyszczenie ekranu przed nowym renderowaniem
        clear_output(wait=True)
        print(f"--- Aktualizacja: {datetime.now().strftime('%H:%M:%S')} ---")
        print(f"Ogólna liczba grup (zaczynających się na '4'): {len(target_groups)}\n")

        # Bezpieczny zapis do pliku XLSX
        filename = "grupy_looker.xlsx"
        try:
            df.to_excel(filename, index=False)
            print(f"Dane poprawnie zapisano do: {filename}\n")
        except PermissionError:
            print(f"BŁĄD ZAPISU: Zamknij plik '{filename}', aby zaktualizować arkusz.\n")
        except Exception as e:
            print(f"Inny błąd podczas zapisu pliku: {e}\n")

        # Wyświetlenie interaktywnej tabeli itables
        show(df, classes="display", lengthMenu=[10, 25, 50, 100])

    except Exception as e:
        print(f"Błąd główny: {e}")

def main():
    INTERVAL = 300 # Odświeżanie co 5 minut (300 s)
    try:
        while True:
            fetch_and_display_groups()
            time.sleep(INTERVAL)
    except KeyboardInterrupt:
        print("\nSkrypt został pomyślnie zatrzymany.")

if __name__ == "__main__":
    main()
