import streamlit as st
import pandas as pd

# Stała wartość podatku VAT (23%)
VAT_RATE = 0.23

# --- Konfiguracja strony ---
st.set_page_config(
    page_title="Magazyn Pełnoekranowy",
    page_icon="💰",
    layout="wide"  # Ustawia tryb szeroki (full-width) dla całej strony
)

# Funkcja obliczająca wartości netto i brutto
@st.cache_data
def oblicz_wartosci(df):
    """Oblicza wartości netto i brutto dla każdej pozycji w DataFrame."""
    # Użycie .copy() aby uniknąć SettingWithCopyWarning
    df = df.copy()
    df['Wartość Netto'] = df['Ilość'] * df['Cena Jednostkowa']
    df['Wartość Brutto (23% VAT)'] = df['Wartość Netto'] * (1 + VAT_RATE)
    return df

# --- Inicjalizacja Danych (Session State) ---

# Inicjalizacja listy towarów (zwiększona i wzbogacona o ceny)
if 'magazyn' not in st.session_state:
    st.session_state.magazyn = [
        {"ID": 1, "Nazwa Towaru": "Klucz francuski 10 cali", "Ilość": 50, "Cena Jednostkowa": 45.50},
        {"ID": 2, "Nazwa Towaru": "Wiertło do metalu 6mm (Opak. 10szt)", "Ilość": 120, "Cena Jednostkowa": 12.00},
        {"ID": 3, "Nazwa Towaru": "Śruby M8x40 (Opakowanie 50szt)", "Ilość": 25, "Cena Jednostkowa": 3.80},
        {"ID": 4, "Nazwa Towaru": "Rękawice robocze skórzane", "Ilość": 200, "Cena Jednostkowa": 15.99},
        {"ID": 5, "Nazwa Towaru": "Taśma izolacyjna czarna", "Ilość": 80, "Cena Jednostkowa": 4.50},
        {"ID": 6, "Nazwa Towaru": "Olej silnikowy 5W-40 (1L)", "Ilość": 40, "Cena Jednostkowa": 35.90},
        {"ID": 7, "Nazwa Towaru": "Kabel sieciowy UTP Kat. 6 (305m)", "Ilość": 10, "Cena Jednostkowa": 450.00},
        {"ID": 8, "Nazwa Towaru": "Opaski zaciskowe (trytytki) 200mm", "Ilość": 500, "Cena Jednostkowa": 0.15},
    ]

# --- Funkcje modyfikujące magazyn ---

def dodaj_towar(nazwa, ilosc, cena):
    """Dodaje nowy towar do listy magazynowej."""
    if not st.session_state.magazyn:
        nowe_id = 1
    else:
        nowe_id = max(item['ID'] for item in st.session_state.magazyn) + 1
        
    st.session_state.magazyn.append({
        "ID": nowe_id,
        "Nazwa Towaru": nazwa,
        "Ilość": ilosc,
        "Cena Jednostkowa": cena,
    })
    st.success(f"Dodano: {nazwa} (Ilość: {ilosc}, Cena/szt: {cena:.2f} PLN)")

def usun_towar(towar_id):
    """Usuwa towar o podanym ID z listy magazynowej."""
    st.session_state.magazyn = [
        item for item in st.session_state.magazyn if item['ID'] != towar_id
    ]
    st.info(f"Usunięto towar o ID: {towar_id}")


# ==========================================================
#                         WIDOK
# ==========================================================

st.title("💰 Stan Magazynu (Pełny Przegląd)")
st.write("Tabela rozciąga się na całą dostępną szerokość strony, prezentując wszystkie niezbędne informacje o inwentarzu i wartościach.")

# --- Główna Tabela Magazynu (Full Width) ---

if st.session_state.magazyn:
    # 1. Konwersja listy słowników na DataFrame Pandas
    df_magazyn = pd.DataFrame(st.session_state.magazyn)
    
    # 2. Obliczenie wartości netto i brutto
    df_magazyn = oblicz_wartosci(df_magazyn)
    
    # 3. Wyświetlenie tabeli w pełnej szerokości
    st.dataframe(
        df_magazyn,
        hide_index=True,
        # Kluczowa zmiana: użycie pełnej szerokości kontenera
        use_container_width=True, 
        column_config={
            "ID": st.column_config.Column("ID", width="small"),
            "Nazwa Towaru": st.column_config.Column("Nazwa Towaru", width="large"),
            "Ilość": st.column_config.NumberColumn("Ilość", width="small", format="%d"),
            "Cena Jednostkowa": st.column_config.NumberColumn("Cena Jednostkowa [PLN]", format="%.2f PLN"),
            "Wartość Netto": st.column_config.NumberColumn("Wartość Netto [PLN]", format="%.2f PLN"),
            "Wartość Brutto (23% VAT)": st.column_config.NumberColumn("Wartość Brutto [PLN]", format="%.2f PLN"),
        }
    )
    
    # 4. Podsumowanie pod tabelą
    st.markdown("---")
    
    suma_netto = df_magazyn['Wartość Netto'].sum()
    suma_brutto = df_magazyn['Wartość Brutto (23% VAT)'].sum()
    
    # Wyświetlenie podsumowania w kolumnach
    sum_col1, sum_col2, sum_col3 = st.columns(3)
    
    with sum_col1:
        st.metric(label="Liczba Różnych Towarów", value=len(df_magazyn))
    with sum_col2:
        st.metric(label="Łączna Wartość Netto Magazynu", value=f"{suma_netto:,.2f} PLN")
    with sum_col3:
        st.metric(label="Łączna Wartość Brutto Magazynu", value=f"{suma_brutto:,.2f} PLN")


else:
    st.info("Magazyn jest pusty!")

# --- Sekcja Akcji (Formularze) ---
st.markdown("---")
st.header("🛠️ Zarządzanie Magazynem")

action_col1, action_col2 = st.columns(2)

# Lewa kolumna: Dodawanie
with action_col1:
    st.subheader("➕ Dodaj Towar")
    with st.form("form_dodaj"):
        nowa_nazwa = st.text_input("Nazwa Towaru", placeholder="np. Klej epoksydowy 2-składnikowy")
        nowa_ilosc = st.number_input("Ilość", min_value=1, value=1, step=1)
        nowa_cena = st.number_input("Cena Jednostkowa [PLN]", min_value=0.01, value=10.00, step=0.01, format="%.2f")

        submitted_add = st.form_submit_button("Dodaj do Magazynu")
        
        if submitted_add:
            if nowa_nazwa and nowa_cena > 0:
                dodaj_towar(nowa_nazwa, nowa_ilosc, nowa_cena)
            else:
                st.error("Wprowadź nazwę towaru i upewnij się, że cena > 0!")

# Prawa kolumna: Usuwanie
with action_col2:
    st.subheader("❌ Usuń Towar")
    dostepne_id = [item['ID'] for item in st.session_state.magazyn]
    
    if dostepne_id:
        with st.form("form_usun"):
            id_do_usuniecia = st.selectbox(
                "Wybierz ID do usunięcia",
                options=dostepne_id,
                # Wartość domyślna to ostatnio dodany element
                index=len(dostepne_id) - 1 if dostepne_id else 0
            )
            submitted_del = st.form_submit_button("Usuń z Magazynu")
            
            if submitted_del:
                usun_towar(id_do_usuniecia)
    else:
        st.warning("Brak towarów do usunięcia.")
