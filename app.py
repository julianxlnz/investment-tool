import streamlit as st
import matplotlib.pyplot as plt
import random
import yfinance as yf
import pandas as pd
import numpy as np

st.title("Investmentplaner für Einsteiger")

st.write("Dieses Tool erstellt eine einfache Investmentstrategie und simuliert die mögliche Vermögensentwicklung.")

# Eingaben

sparrate = st.number_input("Monatliche Sparrate (€)", min_value=0, value=300)

jahre = st.slider("Anlagehorizont (Jahre)", 1, 60, 20)

risiko = st.slider("Risikobereitschaft", 1, 5, 3)


# Portfolio- und ETF-Vorschläge

etf_vorschlaege = {
    1: {
        "portfolio": {
            "MSCI World ETF": 20,
            "Global Bond ETF": 60,
            "Gold ETF": 10,
            "REIT ETF": 10
        },
        "etfs": [
            "iShares Core MSCI World",
            "Vanguard Global Bond",
            "iShares Gold ETF",
            "iShares Global REIT"
        ]
    },
    2: {
        "portfolio": {
            "MSCI World ETF": 35,
            "Global Bond ETF": 50,
            "Gold ETF": 10,
            "REIT ETF": 5
        },
        "etfs": [
            "iShares Core MSCI World",
            "Vanguard Global Bond",
            "iShares Gold ETF",
            "iShares Global REIT"
        ]
    },
    3: {
        "portfolio": {
            "MSCI World ETF": 50,
            "Global Bond ETF": 30,
            "Emerging Markets ETF": 10,
            "REIT ETF": 10
        },
        "etfs": [
            "iShares Core MSCI World",
            "Vanguard Global Bond",
            "iShares MSCI Emerging Markets",
            "iShares Global REIT"
        ]
    },
    4: {
        "portfolio": {
            "MSCI World ETF": 65,
            "Global Bond ETF": 15,
            "Emerging Markets ETF": 10,
            "REIT ETF": 10
        },
        "etfs": [
            "iShares Core MSCI World",
            "Vanguard Global Bond",
            "iShares MSCI Emerging Markets",
            "iShares Global REIT"
        ]
    },
    5: {
        "portfolio": {
            "MSCI World ETF": 80,
            "Emerging Markets ETF": 10,
            "REIT ETF": 10
        },
        "etfs": [
            "iShares Core MSCI World",
            "iShares MSCI Emerging Markets",
            "iShares Global REIT"
        ]
    }
}

etf_ticker = {
    "MSCI World ETF": "URTH",
    "Emerging Markets ETF": "EEM",
    "Global Bond ETF": "BND",
    "Gold ETF": "GLD",
    "REIT ETF": "VNQ"
}

historische_renditen = {}

for asset, ticker in etf_ticker.items():

    daten = yf.download(ticker, period="10y", progress=False)

    close = daten["Close"]

    # falls mehrere Spalten vorhanden sind
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]

    renditen = close.pct_change().dropna()

    historische_renditen[asset] = {
        "mean": renditen.mean(),
        "std": renditen.std()
    }

strategie = etf_vorschlaege[risiko]

st.subheader("Empfohlene Portfolio-Aufteilung")

for asset, anteil in strategie["portfolio"].items():
    st.write(f"{asset}: {anteil} %")


st.subheader("Beispiel ETFs")

for etf in strategie["etfs"]:
    st.write(etf)


# Renditeannahmen

rendite = {
    "MSCI World ETF": 0.07,
    "Emerging Markets ETF": 0.08,
    "Global Bond ETF": 0.03,
    "Gold ETF": 0.02,
    "REIT ETF": 0.04
}

volatilitaet = {
    "MSCI World ETF": 0.15,
    "Emerging Markets ETF": 0.20,
    "Global Bond ETF": 0.05,
    "Gold ETF": 0.10,
    "REIT ETF": 0.12
}

# Simulation

simulationen = 100
endwerte = []

for sim in range(simulationen):

    vermoegen = 0

    for jahr in range(jahre):

        jahresrendite = 0

        for asset, anteil in strategie["portfolio"].items():

            mu = historische_renditen[asset]["mean"] * 252
            sigma = historische_renditen[asset]["std"] * np.sqrt(252)

            zufallsrendite = random.normalvariate(mu, sigma)

            jahresrendite += anteil / 100 * zufallsrendite

        vermoegen = vermoegen * (1 + jahresrendite) + sparrate * 12

    endwerte.append(vermoegen)

endwerte.sort()

worst_case = endwerte[int(simulationen * 0.1)]
median = endwerte[int(simulationen * 0.5)]
best_case = endwerte[int(simulationen * 0.9)]

st.subheader("Simulationsergebnisse")

st.write(f"Worst Case (10%): {worst_case:,.0f} €")
st.write(f"Median: {median:,.0f} €")
st.write(f"Best Case (90%): {best_case:,.0f} €")

st.subheader("Erwartetes Vermögen")

st.write(f"{vermoegen:,.0f} € nach {jahre} Jahren")

# Zielbasierte Planung
st.subheader("Monatliche Sparrate für ein Zielvermögen")

ziel = st.number_input("Gewünschtes Vermögen (€)", min_value=0, value=100_000)

# Berechnung: Endwert = monatliche Rate * ((1 + rendite/12)^(12*Jahre)-1)/(rendite/12)
# Wir nutzen die gewichtete Rendite des gewählten Portfolios

gewichtete_rendite = 0
for asset, anteil in strategie["portfolio"].items():
    gewichtete_rendite += anteil / 100 * rendite[asset]

if gewichtete_rendite > 0:
    # Monatszinssatz
    r_monat = gewichtete_rendite / 12
    n_monate = jahre * 12
    monatliche_sparrate = ziel * r_monat / ((1 + r_monat)**n_monate - 1)
    st.write(f"Du müsstest monatlich ca. {monatliche_sparrate:,.0f} € sparen, um {ziel:,.0f} € zu erreichen.")
else:
    st.write("Für dieses Portfolio ist eine Zielberechnung nicht möglich.")


# Diagramm

fig, ax = plt.subplots()

for sim in range(30):  # 30 Linien anzeigen

    vermoegen = 0
    jahre_liste = []
    vermoegen_liste = []

    for jahr in range(1, jahre + 1):

        jahresrendite = 0

        for asset, anteil in strategie["portfolio"].items():

            mu = rendite[asset]
            sigma = volatilitaet[asset]

            zufallsrendite = random.normalvariate(mu, sigma)

            jahresrendite += anteil / 100 * zufallsrendite

        vermoegen = vermoegen * (1 + jahresrendite) + sparrate * 12

        jahre_liste.append(jahr)
        vermoegen_liste.append(vermoegen)

    ax.plot(jahre_liste, vermoegen_liste)

ax.set_xlabel("Jahre")
ax.set_ylabel("Vermögen (€)")
ax.set_title("Mögliche Vermögensentwicklungen")

st.pyplot(fig)