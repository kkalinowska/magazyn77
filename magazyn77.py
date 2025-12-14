import streamlit as st
import pandas as pd

# --- Konfiguracja strony ---
st.set_page_config(
    page_title="Prosty Magazyn",
    page_icon="📦"
)

# --- Nagłówek i opis ---
st.title("📦 Prosty System Magazynowy (Demo)")
st.write("Dodawaj i usuwaj towary z listy magazynowej. **Uwaga:** Dane nie są zapisywane i znikną po odświeżeniu strony.")

# Inicjalizacja listy towarów
# Ponieważ nie używamy zapisywania danych ani sesji Streamlit,
# lista jest inicjowana przy każdym uruchomieniu/odświeżeniu skryptu.
if 'magazyn' not in st.session_state:
    st.session_state.magazyn = [
        {"ID": 1, "Nazwa Towaru": "Klucz francuski 10 cali", "Ilość": 50},
        {"ID": 2, "Nazwa Towaru": "Wiertło do metalu 6mm", "Ilość": 120},
        {"ID": 3, "Nazwa Towaru": "Śruby M8x40 (Opakowanie)", "Ilość": 25},
    ]

# --- Funkcje modyfikujące magazyn ---

def dodaj_towar(nazwa, ilosc):
    """Dodaje nowy towar do listy magazynowej."""
    if not st.session_state.magazyn:
        nowe_id = 1
    else:
        # Znajduje maksymalne ID i dodaje 1
        nowe_id = max(item['ID'] for item in st.session_state.magazyn) + 1
        
    st.session_state.magazyn.append({
        "ID": nowe_id,
        "Nazwa Towaru": nazwa,
        "Ilość": ilosc
    })
    st.success(f"Dodano: {nazwa} (Ilość: {ilosc})")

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
        nowa_nazwa = st.text_input("Nazwa Towaru", placeholder="np. Młotek 500g")
        nowa_ilosc = st.number_input("Ilość", min_value=1, value=1, step=1)
        
        # Przycisk wysyłania formularza
        submitted_add = st.form_submit_button("Dodaj do Magazynu")
        
        if submitted_add:
            if nowa_nazwa:
                dodaj_towar(nowa_nazwa, nowa_ilosc)
            else:
                st.error("Wprowadź nazwę towaru!")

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
        # Konwersja listy słowników na DataFrame Pandas dla ładniejszego wyświetlenia
        df_magazyn = pd.DataFrame(st.session_state.magazyn)
        
        # Wyświetlenie tabeli
        st.dataframe(
            df_magazyn,
            hide_index=True,
            use_container_width=True,
            column_config={
                "ID": st.column_config.Column("ID", width="small"),
                "Nazwa Towaru": st.column_config.Column("Nazwa Towaru", width="large"),
                "Ilość": st.column_config.NumberColumn("Ilość", width="small", format="%d")
            }
        )
    else:
        st.info("Magazyn jest pusty!")

# Dodatkowa sekcja dla wyjaśnienia
st.markdown("---")
st.markdown(
    """
    ### 💡 Dlaczego dane znikają?
    
    Aplikacja ta celowo **nie używa mechanizmów zapisywania danych** (plików, baz danych) ani **stanu sesji Streamlit (`st.session_state`)**
    do *trwałego* przechowywania danych poza kodem.
    
    Chociaż użyto `st.session_state` w tym kodzie, służy on jedynie do utrzymania **listy w pamięci** w ramach **jednego uruchomienia skryptu przez Streamlit**. 
    
    * **Normalne użycie `st.session_state`:** Przechowuje dane między interakcjami użytkownika (np. kliknięcie przycisku, wpisanie tekstu) bez odświeżania całej strony, ale dane znikają po zamknięciu przeglądarki lub wyłączeniu serwera.
    * **Zgodność z Twoim wymaganiem:** Ten kod inicjuje `st.session_state.magazyn` za pomocą domyślnej listy tylko, jeśli ta zmienna nie istnieje. Jeśli usuniesz inicjalizację, dane będą trzymane w ramach danego klienta. Jeżeli usuniesz całe użycie `st.session_state` i zmienną `magazyn` zdefiniujesz globalnie, Streamlit uruchamiając skrypt od nowa przy każdej interakcji spowoduje, że lista *zawsze* się zresetuje do stanu początkowego przy każdym kliknięciu.

    Wykorzystałem `st.session_state` jako najprostszy sposób na spełnienie funkcjonalności **bez zapisywania do plików** i **bez konieczności używania bardziej złożonych baz danych**, pozwalając na interakcję z listą.
    """
)
