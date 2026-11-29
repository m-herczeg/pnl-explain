import pandas as pd
import matplotlib.pyplot as plt
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)

positions = pd.DataFrame([
    {"instrument": "ES future", "type": "future", "sous_jacent": "ES",
     "quantite": 5, "mult": 50, "delta": 1.00, "gamma": 0.0, "vega": 0.0, "theta": 0.0},
    {"instrument": "ES call 5100", "type": "call", "sous_jacent": "ES",
     "quantite": 10, "mult": 50, "delta": 0.40, "gamma": 0.004, "vega": 6.0, "theta": -1.5},
    {"instrument": "Power Q1 future", "type": "future", "sous_jacent": "NORDIC_Q1",
     "quantite": 10, "mult": 100, "delta": 1.00, "gamma": 0.0, "vega": 0.0, "theta": 0.0},
    {"instrument": "Power Q1 put 60", "type": "put", "sous_jacent": "NORDIC_Q1",
     "quantite": -20, "mult": 100, "delta": -0.35, "gamma": 0.03, "vega": 0.12, "theta": -0.02},
])

positions["prix_instr_j1"] = [5000.0, 60.0, 62.0, 3.20]
positions["prix_instr_j"] = [5030.0, 66.5, 58.5, 5.25]

marche = pd.DataFrame([
    {"sous_jacent": "ES", "prix_j1": 5000.0, "prix_j": 5030.0, "vol_j1": 18.0, "vol_j": 17.0},
    {"sous_jacent": "NORDIC_Q1", "prix_j1": 62.0, "prix_j": 58.5, "vol_j1": 45.0, "vol_j": 50.0},
])

book = positions.merge(marche, on="sous_jacent")

book["d_prix"] = book["prix_j"] - book["prix_j1"]
book["d_vol"] = book["vol_j"] - book["vol_j1"]

book["pnl_delta"] = book["delta"] * book["d_prix"] * book["quantite"] * book["mult"]
book["pnl_gamma"] = 0.5 * book["gamma"] * book["d_prix"] ** 2 * book["quantite"] * book["mult"]
book["pnl_vega"] = book["vega"] * book["d_vol"] * book["quantite"] * book["mult"]
book["pnl_theta"] = book["theta"] * book["quantite"] * book["mult"]
book["pnl_reel"] = (book["prix_instr_j"] - book["prix_instr_j1"]) * book["quantite"] * book["mult"]
book["pnl_explique"] = book["pnl_delta"] + book["pnl_gamma"] + book["pnl_vega"] + book["pnl_theta"]
book["residu"] = book["pnl_reel"] - book["pnl_explique"]

print(book[["instrument", "pnl_delta", "pnl_gamma", "pnl_vega", "pnl_theta"]])

nouveaux = pd.DataFrame([
    {"instrument": "ES future", "sous_jacent": "ES", "quantite": 2, "mult": 50, "prix_trade": 5020.0},
])

nouveaux = nouveaux.merge(marche, on="sous_jacent")
nouveaux["pnl_nouveau"] = (nouveaux["prix_j"] - nouveaux["prix_trade"]) * nouveaux["quantite"] * nouveaux["mult"]
nouveaux["frais"] = abs(nouveaux["quantite"]) * 2.50

synthese = pd.DataFrame({
    "effet": ["Delta", "Gamma", "Vega", "Theta", "Nouveaux trades", "Frais", "Residu"],
    "pnl": [
        book["pnl_delta"].sum(),
        book["pnl_gamma"].sum(),
        book["pnl_vega"].sum(),
        book["pnl_theta"].sum(),
        nouveaux["pnl_nouveau"].sum(),
        -nouveaux["frais"].sum(),
        book["residu"].sum(),
    ],
})

total = synthese["pnl"].sum()
pnl_reel_total = book["pnl_reel"].sum() + nouveaux["pnl_nouveau"].sum() - nouveaux["frais"].sum()

print(f"P&L réel de la journée : {pnl_reel_total} $")
print(synthese)
print(f"P&L total de la journée : {total} $")
print(book[["instrument", "pnl_reel", "pnl_explique", "residu"]])

debut = synthese["pnl"].cumsum() - synthese["pnl"]

couleurs = []
for valeur in synthese["pnl"]:
    if valeur >= 0:
        couleurs.append("green")
    else:
        couleurs.append("red")

plt.figure(figsize=(10, 5))
barres = plt.bar(synthese["effet"], synthese["pnl"], bottom=debut, color=couleurs)
plt.bar_label(barres, fmt="%.0f")
barre_total = plt.bar("Total", total, color="steelblue")
plt.bar_label(barre_total, fmt="%.0f")
plt.axhline(0, color="black", linewidth=0.8)
plt.ylim(0, 9000)
plt.title("P&L explain de la journée")
plt.ylabel("P&L ($)")
plt.tight_layout()
plt.savefig("cascade.png")
plt.show()