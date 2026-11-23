"""
Ireland vs EU-27 comparison of ICT security measures (Eurostat isoc_cisce_ra).
Reads the 'Eurostat_Data' sheet of CRAF_Master_Dataset_v1.xlsx.
Run:  python eurostat_compare.py CRAF_Master_Dataset_v1.xlsx
"""
import sys
import pandas as pd

path = sys.argv[1] if len(sys.argv) > 1 else "CRAF_Master_Dataset_v1.xlsx"
d = pd.read_excel(path, sheet_name="Eurostat_Data", header=2)
d = d[(d["Year"] == 2024) & (d["Unit Code"] == "PC_ENT")]

INDICATORS = {
    "E_SECMGE3":  "At least 3 security measures",
    "E_SECMNAC":  "Network access control",
    "E_SECMOSBU": "Backup",
    "E_SECMLOG":  "Log management",
    "E_SECMGE5":  "At least 5 security measures",
    "E_SECMVPN":  "VPN",
    "E_SECMSPSW": "Strong password policy",
    "E_SECMRASS": "Formal ICT risk assessment",
    "E_SECMDUO":  "Multi-factor authentication",
    "E_SECAWANY": "Security awareness activity",
    "E_SECPOL2":  "Documented security policy",
}

sme = d[d["Enterprise Size"] == "10-249"]
print(f"{'Indicator':32} {'IE':>6} {'EU27':>6} {'IE-EU':>7}")
for code, name in INDICATORS.items():
    ie = sme[(sme["Country Code"] == "IE") & (sme["Indicator Code"] == code)]["Value (%)"].iloc[0]
    eu = sme[(sme["Country Code"] == "EU27_2020") & (sme["Indicator Code"] == code)]["Value (%)"].iloc[0]
    print(f"{name:32} {ie:6.1f} {eu:6.1f} {ie - eu:+7.1f}")

print("\nFormal ICT risk assessment in Ireland, 2024, by size:")
ie = d[(d["Country Code"] == "IE") & (d["Indicator Code"] == "E_SECMRASS")]
for size in ["10-49", "50-249", "GE250"]:
    print(f"  {size:7} {ie[ie['Enterprise Size'] == size]['Value (%)'].iloc[0]:.0f}%")
