import streamlit as st
import pandas as pd

# Stała wartość podatku VAT (23%)
VAT_RATE = 0.23

# --- Konfiguracja strony ---
st.set_page_config(
    page_title="Prosty Magazyn z Cenami",
    page_icon="💰"
)

# --- Nagłówek i opis ---
st.title("📦 System Magazynowy z Wyliczaniem Wartości (Demo)")
st.write("Dodawaj i usuwaj towary. Wartość netto i brutto są obliczane automatycznie. **Uwaga:** Dane znikną po odświeżeniu strony.")

# Funkcja obliczająca wartości netto i brutto
def oblicz_wartosci(df):
    """Oblicza wartości netto i brutto dla każdej pozycji w DataFrame."""
    df['Wartość Netto'] = df['Ilość'] * df['Cena Jednostkowa']
    df['Wartość Brutto (23% VAT)'] = df['Wartość Netto'] * (1 + VAT_RATE)
    return df

# Inicjalizacja listy towarów (zwiększona i wzbogacona o ceny)
if 'magazyn' not in st.session_state:
    st.session_state.magazyn = [
        {"ID": 1, "Nazwa Towaru": "Klucz francuski 10 cali", "Ilość": 50, "Cena Jednostkowa": 45.50},
        {"ID": 2, "Nazwa Towaru": "Wiertło do metalu 6mm (Opak. 10szt)", "Ilość": 120, "Cena Jednostkowa": 12.00},
        {"ID": 3, "Nazwa Towaru": "Śruby M8x40 (Opakowanie 50szt)", "Ilość": 25, "Cena Jednostkowa": 3.80},
        {"ID": 4, "Nazwa Towaru": "Rękawice robocze skórzane", "Ilość": 200, "Cena Jednostkowa": 15.99},
        {"ID": 5, "Nazwa Towaru": "Taśma izolacyjna czarna", "Ilość": 80, "Cena Jednostkowa": 4.50},
        {"ID": 6, "Nazwa Towaru": "Olej silnikowy 5W-40 (1L)", "Ilość": 40, "Cena Jednostkowa": 35.90},
    ]

# --- Funkcje modyfikujące magazyn ---

def dodaj_towar(nazwa, ilosc, cena):
    """Dodaje nowy towar do listy magazynowej."""
    if not st.session_state.magazyn:
        nowe_id = 1
    else:
        # Znajduje maksymalne ID i dodaje 1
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
    # Używamy list comprehension do stworzenia nowej listy bez usuniętego elementu
    st.session_state.magazyn = [
        item for item in st.session_state.magazyn if item['ID'] != towar_id
    ]
    st.info(f"Usunięto towar o ID: {towar_id}")


# --- Kolumny dla interfejsu ---
col1, col2 = st.columns([1, 2])

# Lewa kolumna: Formularze dodawania/usuwania
with col1:
    ### Dodawanie Towaru
    st.header("➕ Dodaj Towar")
    with st.form("form_dodaj"):
        nowa_nazwa = st.text_input("Nazwa Towaru", placeholder="np. Kable JZ 3x1.5mm2 (100m)")
        nowa_ilosc = st.number_input("Ilość", min_value=1, value=1, step=1)
        nowa_cena = st.number_input("Cena Jednostkowa [PLN]", min_value=0.01, value=10.00, step=0.01, format="%.2f")

        # Przycisk wysyłania formularza
        submitted_add = st.form_submit_button("Dodaj do Magazynu")
        
        if submitted_add:
            if nowa_nazwa and nowa_cena > 0:
                dodaj_towar(nowa_nazwa, nowa_ilosc, nowa_cena)
            else:
                st.error("Wprowadź nazwę towaru i upewnij się, że cena > 0!")

    st.markdown("---")
    
    ### Usuwanie Towaru
    st.header("❌ Usuń Towar")
    # Lista dostępnych ID do wyboru
    dostepne_id = [item['ID'] for item in st.session_state.magazyn]
    
    if dostepne_id:
        with st.form("form_usun"):
            id_do_usuniecia = st.selectbox(
                "Wybierz ID do usunięcia",
                options=dostepne_id
            )
            # Przycisk wysyłania formularza
            submitted_del = st.form_submit_button("Usuń z Magazynu")
            
            if submitted_del:
                usun_towar(id_do_usuniecia)
    else:
        st.warning("Brak towarów do usunięcia.")


# Prawa kolumna: Tabela z magazynem
with col2:
    st.header("📋 Stan Magazynu")
    
    if st.session_state.magazyn:
        # 1. Konwersja listy słowników na DataFrame Pandas
        df_magazyn = pd.DataFrame(st.session_state.magazyn)
        
        # 2. Obliczenie wartości netto i brutto
        df_magazyn = oblicz_wartosci(df_magazyn)
        
        # 3. Wyświetlenie tabeli
        st.dataframe(
            df_magazyn,
            hide_index=True,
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
        
        # 4. Podsumowanie
        suma_netto = df_magazyn['Wartość Netto'].sum()
        suma_brutto = df_magazyn['Wartość Brutto (23% VAT)'].sum()
        
        st.metric(label="Łączna Wartość Netto Magazynu", value=f"{suma_netto:,.2f} PLN")
        st.metric(label="Łączna Wartość Brutto Magazynu", value=f"{suma_brutto:,.2f} PLN")

    else:
        st.info("Magazyn jest pusty!")
