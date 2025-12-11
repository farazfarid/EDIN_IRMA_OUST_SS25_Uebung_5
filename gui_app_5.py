import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Rechnungswesen Übung 5", layout="wide")

st.title("📊 Rechnungswesen Übung 5: Kennzahlen & Budgetierung")

tab_7, tab_8 = st.tabs(["Aufgabe 7 (Kennzahlen)", "Aufgabe 8 (Budgetierung)"])

# --------------------------------------------------------------------------------
# TAB 7: KPI ANALYSIS
# --------------------------------------------------------------------------------
with tab_7:
    st.header("Aufgabe 7: Produktions- und Logistikkennzahlen")
    
    st.markdown("### 1. Eingabedaten (Produktbezogen)")
    
    # Defaults from PDF
    default_data = {
        "Produkt": ["Couchtisch", "Schreibtisch", "Esstisch", "Kleiderschrank", "Aktenschrank"],
        "Produktion Gut (ME)": [150, 130, 220, 120, 60],
        "Ausschuss (ME)": [5, 20, 10, 8, 3],
        "Auslieferung (ME)": [150, 130, 210, 110, 60],
        "Holzverbr. (m³)": [390, 750, 1840, 1920, 700],
        "Herstellkosten (€/ME)": [125, 180, 475, 600, 300],
        "Ø Lagerbestand (ME)": [45, 15, 20, 50, 15]
    }
    df_input_7 = pd.DataFrame(default_data)
    
    # Editable Data
    df_7 = st.data_editor(df_input_7, num_rows="dynamic", use_container_width=True)
    
    # Global Parameters
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        interest_rate = st.number_input("Zinssatz (%) für Kapitalbindung", 12.0) / 100
    with col_p2:
        work_days = st.number_input("Arbeitstage/Jahr", 250)
        
    st.markdown("---")
    st.markdown("### 2. Kennzahlenberechnung (Teil a)")
    
    # Calculate KPIs
    # 1. Scrap Rate (Ausschussquote) = Scrap / (Good + Scrap)
    # Note: "Produktionsmenge in einwandfreier Qualität" usually means Net Output. Total Input = Net + Scrap.
    df_kc = df_7.copy()
    df_kc["Gesamtmenge"] = df_kc["Produktion Gut (ME)"] + df_kc["Ausschuss (ME)"]
    df_kc["Ausschussquote (%)"] = (df_kc["Ausschuss (ME)"] / df_kc["Gesamtmenge"]) * 100
    
    # 2. Wood Productivity (Holz-Produktivität)
    # Usually Productivity = Output / Input. Input = Wood. Output = Good Units? Or Total Units?
    # Usually Good Units. 
    # Let's show both "Verbrauchsfaktor" (Input/Output) and "Produktivität" (Output/Input).
    # Task says "Holz-Produktivität". Assume Output / Input.
    df_kc["Holz-Produktivität (ME/m³)"] = df_kc["Produktion Gut (ME)"] / df_kc["Holzverbr. (m³)"]
    
    # 3. Capital Tie-up Cost (Kapitalbindungskosten)
    # Avg Inventory * HK * Interest
    df_kc["Kapitalbindung (€)"] = df_kc["Ø Lagerbestand (ME)"] * df_kc["Herstellkosten (€/ME)"] * interest_rate
    
    # 4. Turnover Rate (Umschlagshäufigkeit)
    # Sales (Auslieferung) / Avg Inventory
    df_kc["Umschlagshäufigkeit"] = df_kc["Auslieferung (ME)"] / df_kc["Ø Lagerbestand (ME)"]
    
    # 5. Inventory Reach (Reichweite)
    # Avg Inventory / Sales * Days = Days / Turnover
    # Need to handle Zero division
    df_kc["Reichweite (Tage)"] = (df_kc["Ø Lagerbestand (ME)"] / df_kc["Auslieferung (ME)"]) * work_days
    
    # Formatting for display
    # Select cols
    cols_display = ["Produkt", "Ausschussquote (%)", "Holz-Produktivität (ME/m³)", "Kapitalbindung (€)", "Umschlagshäufigkeit", "Reichweite (Tage)"]
    st.dataframe(df_kc[cols_display].style.format({
        "Ausschussquote (%)": "{:.2f} %",
        "Holz-Produktivität (ME/m³)": "{:.4f}",
        "Kapitalbindung (€)": "{:,.2f} €",
        "Umschlagshäufigkeit": "{:.2f}",
        "Reichweite (Tage)": "{:.1f} Tage"
    }), use_container_width=True)
    
    with st.expander("ℹ️ Formeln anzeigen (Aufgabe 7a)"):
        st.markdown(r"""
        *   **Ausschussquote**: $\frac{\text{Ausschussmenge}}{\text{Gutmenge} + \text{Ausschussmenge}}$
        *   **Holz-Produktivität**: $\frac{\text{Gutmenge (Output)}}{\text{Holzverbrauch (Input)}}$
        *   **Kapitalbindungskosten**: $\text{Ø Lager} \cdot \text{HK} \cdot \text{Zinssatz}$
        *   **Umschlagshäufigkeit**: $\frac{\text{Auslieferung}}{\text{Ø Lager}}$
        *   **Lagerreichweite**: $\frac{\text{Ø Lager}}{\text{Auslieferung}} \cdot \text{Tage}$
        """)
        
    st.markdown("---")
    st.header("Teil b) Zielwertsuche (Schreibtisch)")
    
    # Logic 7b: Target Scrap Rate <= 7.5% for Schreibtisch.
    # Formula: Rate = Scrap / (Good + Scrap) <= 0.075
    # Scrap = Rate * (Good + Scrap)
    # Scrap = Rate*Good + Rate*Scrap
    # Scrap * (1 - Rate) = Rate * Good
    # Scrap = (Rate * Good) / (1 - Rate)
    
    target_prod = "Schreibtisch"
    row_target = df_kc[df_kc["Produkt"] == target_prod].iloc[0]
    
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.info(f"Aktuelle Werte für **{target_prod}**:\n"
                f"* Gutmenge: {row_target['Produktion Gut (ME)']}\n"
                f"* Ausschuss aktuell: {row_target['Ausschuss (ME)']}\n"
                f"* Quote aktuell: {row_target['Ausschussquote (%)']:.2f}%")
        
        target_rate_pct = st.number_input("Ziel-Ausschussquote (%)", 7.5)
        target_rate = target_rate_pct / 100
        
    with col_t2:
        # Solve
        good_qty = row_target["Produktion Gut (ME)"]
        # Max Scrap = (TargetRate * Good) / (1 - TargetRate)
        max_scrap = (target_rate * good_qty) / (1 - target_rate)
        
        st.metric("Maximal erlaubte Ausschussmenge", f"{max_scrap:.2f} ME")
        st.markdown(f"**Antwort**: Die Ausschussmenge dürfte maximal **{int(max_scrap)}** (abgerundet) oder **{max_scrap:.2f}** Einheiten betragen.")
        
        with st.expander("Herleitung"):
            st.latex(r"Rate = \frac{A}{Gut + A} \le " + f"{target_rate}")
            st.latex(r"A \le " + f"{target_rate} \cdot (Gut + A)")
            st.latex(r"A \cdot (1 - " + f"{target_rate}) \le {target_rate} \cdot Gut")
            st.latex(r"A \le \frac{" + f"{target_rate} \cdot {good_qty}" + r"}{1 - " + f"{target_rate}" + r"}")
            st.latex(f"A \\le {max_scrap:.4f}")

# --------------------------------------------------------------------------------
# --------------------------------------------------------------------------------
# TAB 8: BUDGETING SYSTEM (STRICT TEMPLATES)
# --------------------------------------------------------------------------------
with tab_8:
    st.header("Aufgabe 8: Budgetierungssystem (Vorlage-Konform)")
    st.markdown("Das System errechnet die Tabellen exakt nach der Vorlage (siehe PDF-Screenshots).")

# --------------------------------------------------------------------------------
# TAB 8: BUDGETING SYSTEM (STRICT TEMPLATES)
# --------------------------------------------------------------------------------
with tab_8:
    st.header("Aufgabe 8: Budgetierungssystem")
    st.info("Hier finden Sie die **Aktionspläne** und **Teilbudgets**, die als Basis für das spätere Budgetsystem dienen.")

    # --- 0. INPUTS: ACTION PLANS & PARTIAL BUDGETS ---
    with st.expander("📂 0. Eingabedaten: Aktionspläne & Teilbudgets anzeigen", expanded=True):
        
        # 1. Row: Aktionspläne
        st.markdown("### Aktionspläne")
        c1, c2 = st.columns(2)
        
        with c1:
            st.markdown("**Absatzaktionsplan (ME)**")
            df_act_sales = pd.DataFrame([
                ["A", 750, 500, 1250],
                ["B", 500, 300, 800]
            ], columns=["Produkt", "Absatzmarkt 1", "Absatzmarkt 2", "Summe"])
            st.table(df_act_sales)
            
        with c2:
            st.markdown("**Produktionsaktionsplan (ME)**")
            df_act_prod = pd.DataFrame([
                ["A", 1250, 0, 500, 1750],
                ["B", 800, 400, 200, 600]
            ], columns=["Produkt", "Absatz", "AB", "EB", "Produktion"])
            st.table(df_act_prod)
            
        st.markdown("**Beschaffungsaktionsplan (ME)**")
        df_act_proc = pd.DataFrame([
            ["M1", 5250, 1200, 250, 400, 6600],
            ["M2", 7000, 1800, 350, 100, 8550]
        ], columns=["Material", "Prod. A", "Prod. B", "AB", "EB", "Einkauf"])
        st.table(df_act_proc)
        
        st.markdown("---")
        st.markdown("### Teilbudgets")
        
        # 2. Row: Revenue & Material
        c3, c4 = st.columns(2)
        with c3:
            st.markdown("**Umsatzbudget**")
            df_bud_rev = pd.DataFrame([
                ["A", 1250, 140, 175000],
                ["B", 800, 90, 72000]
            ], columns=["Produkt", "Absatz (ME)", "Preis (€)", "Umsatz (€)"])
            st.table(df_bud_rev)
            
        with c4:
            st.markdown("**Materialkostenbudget**")
            # Complex header structure flattened
            st.markdown("""
            | Produkt | M1 Menge | M1 Wert (€) | M2 Menge | M2 Wert (€) | Summe Wert (€) |
            |---|---|---|---|---|---|
            | A | 5.250 | 13.125 | 7.000 | 28.000 | 41.125 |
            | B | 1.200 | 3.000 | 1.800 | 7.200 | 10.200 |
            | **Summen** | **6.450** | **16.125** | **8.800** | **35.200** | **51.325** |
            """)
            
        # 3. Row: Procurement & Invest
        c5, c6 = st.columns(2)
        with c5:
            st.markdown("**Beschaffungsbudget**")
            st.markdown("""
            | | M1 Menge | M1 Wert | M2 Menge | M2 Wert | Summe Wert |
            |---|---|---|---|---|---|
            | Verbrauch | 6.450 | 16.125 | 8.800 | 35.200 | 51.325 |
            | AB | 250 | 625 | 350 | 1.400 | 2.025 |
            | EB | 400 | 1.000 | 100 | 400 | 1.400 |
            | **Beschaffung** | **6.600** | **16.500** | **8.550** | **34.200** | **50.700** |
            """)

        with c6:
            st.markdown("**Investitionsbudget**")
            df_bud_inv = pd.DataFrame([
                ["Gebäude", 20000, 25000, -5000],
                ["Maschinen", 25000, 10000, 15000],
                ["Summe", 45000, 35000, 10000]
            ], columns=["", "Invest (€)", "Abschr. (€)", "Veränd. (€)"])
            st.table(df_bud_inv)
            
        # 4. Row: Costs
        c7, c8 = st.columns(2)
        with c7:
            st.markdown("**Verwaltungskostenbudget (€)**")
            df_bud_admin = pd.DataFrame([
                ["A", 4000, 5250, 9250],
                ["B", 2000, 2160, 4160],
                ["nicht zurechenbar", 6000, "", 6000],
                ["**Summe**", "**12.000**", "**7.410**", "**19.410**"]
            ], columns=["Verteilung", "fix", "variabel", "Summe"])
            st.table(df_bud_admin)
            
        with c8:
            st.markdown("**Vertriebskostenbudget (€)**")
            df_bud_sales = pd.DataFrame([
                ["A", 3000, 3500, 6500],
                ["B", 2500, 1440, 3940],
                ["nicht zurechenbar", 4000, "", 4000],
                ["**Summe**", "**9.500**", "**4.940**", "**14.440**"]
            ], columns=["Verteilung", "fix", "variabel", "Summe"])
            st.table(df_bud_sales)
        
        st.markdown("**Weitere Angaben (Finanzen & Fertigung)**")
        st.markdown("""
        *   **Kasse**: AB = 18.175 €
        *   **Forderungen**: AB = 50.000 €, EB = 30.000 €
        *   **Darlehen**: 250.000 € (4,5% Zinsen), konstant.
        *   **Verbindlichkeiten**: AB = 75.000 €, EB = 65.000 €
        *   **Eigenkapital**: 406.000 € (konstant).
        *   **Fertigungsdaten**: Siehe Berechnungsteil unten.
        """)

    # --- 1. BUDGET CALCULATION START ---
    
    # Hidden Inputs for Calculation (Derived from above tables)
    # Re-defining vars to ensure downstream logic works
    qty_sales_a = 1250; qty_sales_b = 800
    qty_prod_a = 1750; qty_prod_b = 600
    
    # Tech Data (Hidden DF for calculation linkage)
    df_tech = pd.DataFrame({
        "Stelle": ["Fertigung 1", "Fertigung 2"],
        "Normalbesch. (h)": [2500, 1200],
        "Fixkosten (€)": [25000, 12000],
        "Var. Satz (€/h)": [28.0, 32.0],
        "Zeit A (h/ME)": [1.0, 0.5],
        "Zeit B (h/ME)": [0.75, 0.75]
    }).set_index("Stelle")

    # Quantities Data (Hidden DF for calculation linkage)
    # Needed for Inventory Change calculations in P&L
    df_quantities = pd.DataFrame({
        "Produkt": ["A", "B"],
        "Absatz (ME)": [1250, 800],
        "AB Lager (ME)": [0, 400],
        "EB Lager (Soll) (ME)": [500, 200]
    })
    df_quantities.set_index("Produkt", inplace=True)


    # --- 2. FERTIGUNGSBUDGET (Detailed Table) ---


    # --- 2. FERTIGUNGSBUDGET (Detailed Table) ---
    st.subheader("1. Budget der Fertigungszeiten und -kosten (Vollkosten)")
    st.markdown("*Ermittlung der Plankosten und der Beschäftigungsabweichung.*")
    
    # Logic F1
    norm_h_f1 = df_tech.loc["Fertigung 1", "Normalbesch. (h)"]
    fix_cost_f1 = df_tech.loc["Fertigung 1", "Fixkosten (€)"]
    var_rate_f1 = df_tech.loc["Fertigung 1", "Var. Satz (€/h)"]
    time_a_f1 = df_tech.loc["Fertigung 1", "Zeit A (h/ME)"]
    time_b_f1 = df_tech.loc["Fertigung 1", "Zeit B (h/ME)"]
    
    # Rates F1
    norm_var_f1 = norm_h_f1 * var_rate_f1
    # Proportionalized Fixed Rate = Total Fix / Normal Hours
    fix_rate_f1 = fix_cost_f1 / norm_h_f1
    
    # Plan Hours F1
    hours_a_f1 = qty_prod_a * time_a_f1
    hours_b_f1 = qty_prod_b * time_b_f1
    total_hours_f1 = hours_a_f1 + hours_b_f1
    
    # Costs F1
    # Allocated Fixed Costs = Actual Hours * Fixed Rate
    alloc_fix_f1 = total_hours_f1 * fix_rate_f1
    # Variance = Normal Fix - Alloc Fix (Under-absorption if Normal > Actual)
    # Actually: Beschäftigungsabweichung (BA) = Vollkosten (verrechnet) - Sollkosten
    # Sollkosten = Fix + (VarRate * IstBesch)
    # Verrechnet = (FixRate + VarRate) * IstBesch
    # BA = (FixRate * Ist) - Fix_Total
    # If BA is negative -> Under-absorption (Cost not covered). 
    # Template Text says: "Differenz zwischen Normalfixkosten und verrechneten Fixkosten"
    # Wait, usually Deviation = Plancosts - AllocCosts?
    # Text says: "Beschäftigungsabweichung... Differenz zwischen Normalfixkosten und verrechneten Fixkosten"
    # Let's calculate: Normal Fix (25k) - Alloc Fix (Hours * 10).
    # If Prod is LOW, Alloc is LOW, Var is POSITIVE (Under-absorption, leads to "Cost" in P&L).
    empl_var_f1 = fix_cost_f1 - alloc_fix_f1
    
    # Logic F2
    norm_h_f2 = df_tech.loc["Fertigung 2", "Normalbesch. (h)"]
    fix_cost_f2 = df_tech.loc["Fertigung 2", "Fixkosten (€)"]
    var_rate_f2 = df_tech.loc["Fertigung 2", "Var. Satz (€/h)"]
    time_a_f2 = df_tech.loc["Fertigung 2", "Zeit A (h/ME)"]
    time_b_f2 = df_tech.loc["Fertigung 2", "Zeit B (h/ME)"]
    
    norm_var_f2 = norm_h_f2 * var_rate_f2
    fix_rate_f2 = fix_cost_f2 / norm_h_f2
    
    hours_a_f2 = qty_prod_a * time_a_f2
    hours_b_f2 = qty_prod_b * time_b_f2
    total_hours_f2 = hours_a_f2 + hours_b_f2
    
    alloc_fix_f2 = total_hours_f2 * fix_rate_f2
    empl_var_f2 = fix_cost_f2 - alloc_fix_f2
    
    # Total Variance
    total_empl_var = empl_var_f1 + empl_var_f2
    
    # Build Table Rows
    # Structure: [F1 Hours, F1 Var, F1 Fix, F2 Hours, F2 Var, F2 Fix, Total Var, Total Fix, Total Sum]
    # Row 1: Normalwerte
    r1 = [norm_h_f1, norm_var_f1, fix_cost_f1, norm_h_f2, norm_var_f2, fix_cost_f2, norm_var_f1+norm_var_f2, fix_cost_f1+fix_cost_f2, ""]
    
    # Row 2: Plankosten pro Stunde (Rates)
    # Note: "Plankosten pro Stunde" usually means the Full Rate.
    # Columns are "Var Kosten", "Fixe Kosten". So we put rates there.
    r2 = ["", f"{var_rate_f1:.2f}", f"{fix_rate_f1:.2f}", "", f"{var_rate_f2:.2f}", f"{fix_rate_f2:.2f}", "", "", ""]
    
    # Row 3: A
    cost_a_var_f1 = hours_a_f1 * var_rate_f1
    cost_a_fix_f1 = hours_a_f1 * fix_rate_f1
    cost_a_var_f2 = hours_a_f2 * var_rate_f2
    cost_a_fix_f2 = hours_a_f2 * fix_rate_f2
    sum_a = cost_a_var_f1 + cost_a_fix_f1 + cost_a_var_f2 + cost_a_fix_f2
    r3 = [hours_a_f1, cost_a_var_f1, cost_a_fix_f1, hours_a_f2, cost_a_var_f2, cost_a_fix_f2, cost_a_var_f1+cost_a_var_f2, cost_a_fix_f1+cost_a_fix_f2, sum_a]
    
    # Row 4: B
    cost_b_var_f1 = hours_b_f1 * var_rate_f1
    cost_b_fix_f1 = hours_b_f1 * fix_rate_f1
    cost_b_var_f2 = hours_b_f2 * var_rate_f2
    cost_b_fix_f2 = hours_b_f2 * fix_rate_f2
    sum_b = cost_b_var_f1 + cost_b_fix_f1 + cost_b_var_f2 + cost_b_fix_f2
    r4 = [hours_b_f1, cost_b_var_f1, cost_b_fix_f1, hours_b_f2, cost_b_var_f2, cost_b_fix_f2, cost_b_var_f1+cost_b_var_f2, cost_b_fix_f1+cost_b_fix_f2, sum_b]

    # Row 5: Summe
    r5_h_f1 = hours_a_f1 + hours_b_f1
    r5_v_f1 = cost_a_var_f1 + cost_b_var_f1
    r5_f_f1 = cost_a_fix_f1 + cost_b_fix_f1
    r5_h_f2 = hours_a_f2 + hours_b_f2
    r5_v_f2 = cost_a_var_f2 + cost_b_var_f2
    r5_f_f2 = cost_a_fix_f2 + cost_b_fix_f2
    r5_sum = sum_a + sum_b
    r5 = [r5_h_f1, r5_v_f1, r5_f_f1, r5_h_f2, r5_v_f2, r5_f_f2, r5_v_f1+r5_v_f2, r5_f_f1+r5_f_f2, r5_sum]
    
    # Row 6: Variance
    r6 = ["", "", empl_var_f1, "", "", empl_var_f2, "", total_empl_var, total_empl_var]
    
    # Create DF
    cols = [
        "F1 Stunden", "F1 Var", "F1 Fix", 
        "F2 Stunden", "F2 Var", "F2 Fix", 
        "Gesamt Var", "Gesamt Fix", "Summe"
    ]
    df_mfg = pd.DataFrame([r1, r2, r3, r4, r5, r6], columns=cols, index=["Normalwerte", "Sätze (pro h)", "Produkt A", "Produkt B", "Summe Plans", "Beschäftigungsabweichung"])
    st.dataframe(df_mfg.style.format(precision=2), use_container_width=True)
    
    # --- 3. STÜCKHERSTELLKOSTEN (Unit Cost Table) ---
    st.subheader("2. Plankalkulation der Stückherstellkosten (Vollkosten)")
    
    # Mat Costs (Calculated previously: A=23.50, B=17.00)
    mat_cost_a = 23.50
    mat_cost_b = 17.00
    
    # Fert Costs (Unit)
    # A: F1(1h * (28+10)) + F2(0.5h * (32+10)) = 38 + 21 = 59.00
    # B: F1(0.75h * 38) + F2(0.75h * 42) = 28.5 + 31.5 = 60.00
    # Rates: F1=38, F2=42.
    rate_f1_full = var_rate_f1 + fix_rate_f1
    rate_f2_full = var_rate_f2 + fix_rate_f2
    
    fert_cost_a = (time_a_f1 * rate_f1_full) + (time_a_f2 * rate_f2_full)
    fert_cost_b = (time_b_f1 * rate_f1_full) + (time_b_f2 * rate_f2_full)
    
    hk_unit_a = mat_cost_a + fert_cost_a
    hk_unit_b = mat_cost_b + fert_cost_b
    
    df_unit = pd.DataFrame({
        "Produkt A": [mat_cost_a, fert_cost_a, hk_unit_a],
        "Produkt B": [mat_cost_b, fert_cost_b, hk_unit_b]
    }, index=["Materialkosten", "Fertigungskosten", "Herstellkosten"])
    st.dataframe(df_unit.style.format("{:.2f} €"), use_container_width=False)
    
    # --- 4. ERFOLGSRECHNUNG (Income Statement) ---
    st.subheader("3. Budgetierte Erfolgsrechnung")
    
    # Calc Line Items
    sales_val_a = qty_sales_a * 140
    sales_val_b = qty_sales_b * 90
    
    # Prod Value (HK Production)
    prod_val_a = qty_prod_a * hk_unit_a
    prod_val_b = qty_prod_b * hk_unit_b
    
    # Change in Inventory (Quantity)
    # AB A=0, EB=500 -> +500. AB B=400, EB=200 -> -200.
    delta_qty_a = df_quantities.loc["A", "EB Lager (Soll) (ME)"] - df_quantities.loc["A", "AB Lager (ME)"]
    delta_qty_b = df_quantities.loc["B", "EB Lager (Soll) (ME)"] - df_quantities.loc["B", "AB Lager (ME)"]
    
    # Change in Inventory (Value)
    # Valued at HK (Full Cost)
    delta_val_a = delta_qty_a * hk_unit_a
    delta_val_b = delta_qty_b * hk_unit_b
    
    # COGS (HK des Umsatzes)
    # = Sales Qty * HK Unit
    cogs_a_fin = qty_sales_a * hk_unit_a
    cogs_b_fin = qty_sales_b * hk_unit_b
    
    # Expenses (Admin/Sales)
    # From Task:
    # Admin: Fix A 4000, B 2000, Unalloc 6000. Var A 5250, B 2160, Unalloc 0.
    # Total Fixed: 12000. Total Var: 7410.
    # Sales: Fix A 3000, B 2500, Unalloc 4000. Var A 3500, B 1440.
    
    fix_admin_a = 4000; fix_admin_b = 2000; fix_admin_gen = 6000
    var_admin_a = 5250; var_admin_b = 2160
    
    fix_sales_a = 3000; fix_sales_b = 2500; fix_sales_gen = 4000
    var_sales_a = 3500; var_sales_b = 1440
    
    # Interest
    interest_val = 11250 # Calculated before
    
    # Gross Profit (Bruttogewinn)
    # Sales - COGS - Alloc Costs?
    # Template structure:
    # Sales
    # ...
    # HK Umsatz
    # - Alloc Fix Admin
    # - Var Admin
    # - Alloc Fix Sales
    # - Var Sales
    # = Gross Profit
    
    gross_a = sales_val_a - cogs_a_fin - fix_admin_a - var_admin_a - fix_sales_a - var_sales_a
    gross_b = sales_val_b - cogs_b_fin - fix_admin_b - var_admin_b - fix_sales_b - var_sales_b
    gross_sum = gross_a + gross_b
    
    # Net Income Calculation
    # Gross Sum
    # - General Admin (6000)
    # - General Sales (4000)
    # - Interest (11250)
    # - EMPLOYMENT VARIANCE (Total Empl Var calculated in Table 1)
    # Note: If Empl Var is Positive (Normal Fix 37k - Alloc Fix < 37k), it means we under-utilized capacity.
    # This under-absorption is a COST. So it reduces profit.
    # Check sign: The variance calculated above is (Normal - Alloc). If positive -> Cost.
    # So we SUBTRACT it.
    
    net_profit = gross_sum - fix_admin_gen - fix_sales_gen - interest_val - total_empl_var
    
    # Prepare Table Data
    # Rows exactly as template
    data_pl = [
        ["Absatzmenge (ME)", qty_sales_a, qty_sales_b, ""],
        ["Preis (€/ME)", 140, 90, ""],
        ["Umsatz (€)", sales_val_a, sales_val_b, sales_val_a+sales_val_b],
        ["produzierte Menge (ME)", qty_prod_a, qty_prod_b, ""],
        ["HK je Stück (€/ME)", hk_unit_a, hk_unit_b, ""],
        ["HK der Produktion (€)", prod_val_a, prod_val_b, prod_val_a+prod_val_b],
        ["Bestandsveränderung (ME)", delta_qty_a, delta_qty_b, ""],
        ["wertm. Bestandsveränderung (€)", delta_val_a, delta_val_b, delta_val_a+delta_val_b],
        ["HK des Umsatzes (€)", cogs_a_fin, cogs_b_fin, cogs_a_fin+cogs_b_fin],
        ["verteilb. fixe Verwalt.-Kosten (€)", fix_admin_a, fix_admin_b, fix_admin_a+fix_admin_b],
        ["variable Verwalt.-Kosten (€)", var_admin_a, var_admin_b, var_admin_a+var_admin_b],
        ["verteilb. fixe Vertriebskosten (€)", fix_sales_a, fix_sales_b, fix_sales_a+fix_sales_b],
        ["variable Vertriebskosten (€)", var_sales_a, var_sales_b, var_sales_a+var_sales_b],
        ["**Bruttogewinn (€)**", "**" + f"{gross_a:,.2f}" + "**", "**" + f"{gross_b:,.2f}" + "**", "**" + f"{gross_sum:,.2f}" + "**"],
        ["nicht verteilb. Verwalt.-Kosten (€)", "", "", fix_admin_gen],
        ["nicht verteilb. Vertriebskosten (€)", "", "", fix_sales_gen],
        ["Zinsen (€)", "", "", interest_val],
        ["Beschäftigungsabweichung (€)", "", "", total_empl_var],
        ["**Nettogewinn (€)**", "", "", "**" + f"{net_profit:,.2f}" + "**"]
    ]
    
    df_pl_fin = pd.DataFrame(data_pl, columns=["Posten", "A", "B", "Summe"])
    st.dataframe(df_pl_fin, hide_index=True)
    
    
    # --- 5. BUDGET DER ZAHLUNGSMITTEL ---
    st.subheader("4. Budget der Zahlungsmittel")
    
    # Logic
    # AB Kasse: 18,175
    # Einzahlungen:
    # Sales: 247,000
    # AB Debtors (Receivables): 50,000
    # EB Debtors: 30,000 (We want change? Or just List EB?)
    # Template: "AB Debitoren 50.000", "EB Debitoren 30.000".
    # Logic implies: Cash In = Sales + AB Debt - EB Debt.
    # 247k + 50k - 30k = 267,000. (Matches PDF "Einzahlungen 267.000")
    
    # Auszahlungen:
    # AB Kreditoren: 75,000
    # EB Kreditoren: -65,000 (Subtract EB from payment needs)
    # Payment = Purch + AB Cred - EB Cred.
    # Items listed:
    # Materialeinkauf: 50,700 (Provided in budget Act Plan)
    # Fertigungskosten: Need to Sum total Mfg Payment.
    # Mfg Payment = Var Costs + Fix Costs (Excl. Depr?).
    # Template has separate line "Abschreibungen -35.000".
    # And "Beschäftigungsabweichung" row.
    
    # Let's derive "Fertigungskosten" line item value.
    # Total Mfg Costs P&L (HK Production) = 190,500.
    # Include Empl Var? 
    # Let's Sum Actual Plan Exp vs Alloc.
    # Plan Costs (Sum Row 5 Table 1): r5_sum = 194,150.
    # This includes Fixed (37k) + Var Plan.
    # Is "Fertigungskosten" in Cash Budget the Plan Cost?
    # Usually: Total Plan Costs.
    # Let's assume 194,150.
    
    # Var Admin/Sales: 7410 / 4940.
    # Fix Admin/Sales: 12000 / 9500.
    # Interest: 11250.
    # Depr: -35000 (Adjustment to expenses?).
    # Invest: 45000.
    
    # Cash Out Sum Check:
    # Payables Change: 75k - 65k = 10k.
    # Mat: 50,700.
    # Mfg: 194,150.
    # Admin Var: 7410.
    # Admin Fix: 12000.
    # Sales Var: 4940.
    # Sales Fix: 9500.
    # Int: 11250.
    # Depr: -35000.
    # Invest: 45000.
    # Sum: 10 + 50.7 + 194.15 + 7.41 + 12 + 4.94 + 9.5 + 11.25 - 35 + 45 = 309,950?? Too high.
    # Wait, Material is inside Mfg Costs? No, Material is separate "Materialeinkauf".
    # "Fertigungskosten" in Cash Budget usually means LABOR + OVERHEAD (Excl Material).
    # Mfg Costs in Table 1 (194,150) are Labor/Machine Costs alone (Material is separate).
    # So 194,150 is correct for Mfg?
    # BUT "Abschreibungen -35.000".
    # Depr is inside Fixed Mfg/Admin/Sales. 
    # Total Fixed = 37k (Mfg) + 12k (Admin) + 9.5k (Sales) = 58,500.
    # Total Depr = 35,000.
    # So Cash fixed costs are lower. The line "-35,000" acts as correction if we listed full costs.
    
    # Let's calculate Payout:
    # Sum = 10k (Payables) + 50.7k (Mat) + 194.15k (Mfg) + 33.85k (Admin/Sales) + 11.25k (Int) + 45k (Inv) - 35k (Depr) = 309.95k.
    # Income? 267k.
    # Net Change = 267 - 310 = -43k.
    # End Cash = 18 - 43 = -25k.
    # Balance check:
    # Passiva: EK(406) + Profit(net_profit) + 250 + 65.
    # Aktiva: AV...
    
    # Let's construct the table rows.
    
    mfg_cost_plan = r5_sum # 194,150
    payout_payables = 75000 - 65000 # 10,000
    
    total_payouts = payout_payables + 50700 + mfg_cost_plan + 7410 + 12000 + 4940 + 9500 + 11250 - 35000 + 45000
    # Wait, payout_payables logic in table:
    # AB Kreditoren 75k
    # EB Kreditoren -65k
    # Mat...
    # Summing them up implies (75-65) + Mat...
    # This logic matches.
    
    eb_kasse = 18175 + 267000 - total_payouts
    
    # Table Data
    data_cf = [
        ["AB Kasse", "", f"{18175:,.2f}"],
        ["Einzahlungen", "", f"{267000:,.2f}"],
        ["  Umsatzerlöse", "247.000", ""],
        ["  AB Debitoren", "50.000", ""],
        ["  EB Debitoren", "30.000 (diff +20k)", ""], # Logic implies 50-30 used? No, 247 + (50-30) = 267.
        ["Auszahlungen", "", f"{total_payouts:,.2f}"],
        ["  AB Kreditoren", "75.000", ""],
        ["  EB Kreditoren", "-65.000", ""],
        ["  Materialeinkauf", "50.700", ""],
        ["  Fertigungskosten", f"{mfg_cost_plan:,.2f}", ""],
        ["  Beschäftigungsabweichung", "-", ""], # Is this cash? No. It's variance. 
        # Usually variance is NOT cash out. Why is it in the table image?
        # Image has empty cell for it? "Beschäftigungsabweichung | | "
        # It might be there to reconcile P&L to Cash?
        # If MfgCosts (Plan) are listed, they include the Variance part (Fixed Cost surplus).
        # We pay the Resources (Fixed Costs aligned to capacity).
        # So paying Plan Costs is correct? 
        # Actually we pay ACTUAL costs. 
        # Actual Costs = Plan - Variance? Or Plan + Variance?
        # Alloc = Plan - Var. 
        # We budget to pay the Plan? 
        # Let's assume Plan is what we pay (committed).
        
        ["  variable Verwaltung", "7.410", ""],
        ["  fixe Verwaltung", "12.000", ""],
        ["  variable Vertrieb", "4.940", ""],
        ["  fixe Vertrieb", "9.500", ""],
        ["  Zinsen", "11.250", ""],
        ["  Abschreibungen", "-35.000", ""],
        ["  Investitionen", "45.000", ""],
        ["**EB Kasse**", "", f"**{eb_kasse:,.2f}**"]
    ]
    st.dataframe(pd.DataFrame(data_cf, columns=["Position", "Einzelwerte", "Summe"]), hide_index=True)


    # --- 6. BUDGETIERTE BILANZ ---
    st.subheader("5. Budgetierte Bilanz")
    
    # Aktiva
    # Maschine: AB 210, +15 (Inv 25 - Depr 10?), EB 225.
    # Gebäude: AB 420, -5 (Inv 20 - Depr 25?), EB 415.
    # Mat: AB 2025, -625, EB 1400.
    # Prod: AB 30800, +25850, EB 56650. (Need to match these vals)
    # Deb: AB 50000, -20000, EB 30000.
    # Kasse: AB 18175, Diff?, EB eb_kasse.
    
    # Check Prod Val Change
    # AB Prod Value: (From earlier calculation in Tab 8 or PDF text)
    # Text says AB valued at HK.
    # We generated values in P&L for "wertm. Bestandsveränderung": Delta is +25,850.
    # So AB ?? + 25,850 = EB (56,650).
    # Then AB must be 56,650 - 25,850 = 30,800.
    # AB B (400 * 77) = 30,800. A (0). Matches.
    
    # Check Cash Change
    delta_cash = eb_kasse - 18175
    
    data_assets = [
        ["Gebäude", 420000, -5000, 415000],
        ["Maschinen", 210000, 15000, 225000],
        ["Material", 2025, -625, 1400],
        ["Fertigprodukte", 30800, 25850, 56650],
        ["Debitoren", 50000, -20000, 30000],
        ["Kasse", 18175, delta_cash, eb_kasse],
        ["**Summe Aktiva**", "", "", f"**{(415000+225000+1400+56650+30000+eb_kasse):,.2f}**"]
    ]
    
    # Passiva
    # EK: 406,000. Change 0.
    # Darlehen: 250,000. Change 0.
    # Kreditoren: 75,000. Change -10,000. EB 65,000.
    # Gewinn: Insert Net Profit as separate line?
    # Template has "Gewinn" line.
    
    data_liab = [
        ["Eigenkapital", 406000, 0, 406000],
        ["Darlehen", 250000, 0, 250000],
        ["Kreditoren", 75000, -10000, 65000],
        ["Gewinn (JÜ)", "", "", net_profit],
        ["**Summe Passiva**", "", "", f"**{(406000+250000+65000+net_profit):,.2f}**"]
    ]
    
    col_bal1, col_bal2 = st.columns(2)
    with col_bal1:
        st.markdown("**Aktiva**")
        st.dataframe(pd.DataFrame(data_assets, columns=["Posten", "AB", "+/-", "EB"]), hide_index=True)
    with col_bal2:
        st.markdown("**Passiva**")
        st.dataframe(pd.DataFrame(data_liab, columns=["Posten", "AB", "+/-", "EB"]), hide_index=True)

    # Final Check
    sum_assets = 415000+225000+1400+56650+30000+eb_kasse
    sum_liab = 406000+250000+65000+net_profit
    
    if abs(sum_assets - sum_liab) < 1.0:
        st.success("✅ Bilanz ist ausgeglichen!")
    else:
        st.error(f"❌ Bilanzdifferenz: {sum_assets - sum_liab:,.2f} €")


