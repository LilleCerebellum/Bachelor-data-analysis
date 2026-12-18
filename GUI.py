import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm
import altair as alt
import streamlit as st
from flowitMockup import vis_flowit_mockup


st.set_page_config(layout="centered")


filename2026 = "Akutafd-010126-310826 (version 2).xlsx"
filename2025 = "Akutafd datasæt 2025.xlsx"


@st.cache_data(show_spinner="Indlæser og forbereder data...")
def load_and_prepare():
    df1 = pd.read_excel(
        filename2026,
        sheet_name="Data Akutafd-010126-310826",
    
    )

    df2 = pd.read_excel(
        filename2025,
        sheet_name="Akutafd-010125-311225",
        
    )

    df = pd.concat([df1, df2], ignore_index=True)

    dato_cols = [
        "Pl.prvt.dato", "Prvt.dato", "Modtag.dato",
        "Analysedato", "Godk.dato"
    ]

    kl_cols = [
        "Pl.prvt.kl", "Prvt.kl", "Modtag.kl",
        "Ana.kl.", "Godk.kl."
    ]

    for col in dato_cols:
        df[col] = pd.to_datetime(
            df[col],
            format="%d/%m/%Y",
            errors="coerce"
        )

    for col in kl_cols:
        klokkeslaet = df[col].astype(str).str.extract(
            r"(\d{1,2}:\d{2}:\d{2}(?:\.\d+)?)",
            expand=False
        )
        df[col] = pd.to_timedelta(
            klokkeslaet,
            errors="coerce"
        )

    df["UgedagPrvt"] = df["Prvt.dato"].dt.day_name()

    df["Pl.prvt_datetime"] = df["Pl.prvt.dato"] + df["Pl.prvt.kl"]
    df["Prvt_datetime"] = df["Prvt.dato"] + df["Prvt.kl"]
    df["Modtag_datetime"] = df["Modtag.dato"] + df["Modtag.kl"]
    df["Analyse_datetime"] = df["Analysedato"] + df["Ana.kl."]
    df["Godk_datetime"] = df["Godk.dato"] + df["Godk.kl."]

    df["Planlagt til prøvetagning"] = (
        df["Prvt_datetime"] - df["Pl.prvt_datetime"]
    ).dt.total_seconds() / 60

    df["Prøvetagning til modtagelse"] = (
        df["Modtag_datetime"] - df["Prvt_datetime"]
    ).dt.total_seconds() / 60

    df["Modtagelse til analyse"] = (
        df["Analyse_datetime"] - df["Modtag_datetime"]
    ).dt.total_seconds() / 60

    df["Analyse til godkendelse"] = (
        df["Godk_datetime"] - df["Analyse_datetime"]
    ).dt.total_seconds() / 60

    df["FlowtidAktuelt_min"] = (
        df["Godk_datetime"] - df["Prvt_datetime"]
    ).dt.total_seconds() / 60

    df["FlowtidAktuelt_timer"] = df["FlowtidAktuelt_min"] / 60

    df["FlowtidPlanlagt_min"] = (
        df["Godk_datetime"] - df["Pl.prvt_datetime"]
    ).dt.total_seconds() / 60

    df["FlowtidPlanlagt_timer"] = df["FlowtidPlanlagt_min"] / 60

    time_intervals = [
        "00-01", "01-02", "02-03", "03-04", "04-05", "05-06",
        "06-07", "07-08", "08-09", "09-10", "10-11", "11-12",
        "12-13", "13-14", "14-15", "15-16", "16-17", "17-18",
        "18-19", "19-20", "20-21", "21-22", "22-23", "23-24"
    ]

    hour_bins = list(range(25))

    df["Pl.prvt.kl.interval"] = pd.cut(
        df["Pl.prvt.kl"].dt.total_seconds() // 3600,
        bins=hour_bins,
        labels=time_intervals,
        right=False
    )

    df["Prvt.kl.interval"] = pd.cut(
        df["Prvt.kl"].dt.total_seconds() // 3600,
        bins=hour_bins,
        labels=time_intervals,
        right=False
    )

    return df


df = load_and_prepare()


# ---------- FILTRE ----------

valgAAR = st.selectbox(
    "2025 eller 2026",
    options=["Begge", "2025", "2026"]
)

valgPRVT_STED = st.selectbox(
    "Vælg Prvt.stedgeo",
    options=["Begge", "Tages nu", "Tages på runde"]
)

valgKVNT_NAVN = st.selectbox(
    "Vælg Kvnt.navn",
    options=[
        "Alle",
        "Kreatinin;P",
        "C-reaktivt protein [CRP];P",
        "Leukocytter;B",
        "Fibrin D-Dimer;P"
    ]
)


valgUgedag = st.selectbox(
    "Vælg Ugedag",
    options=[
        "Alle",
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
    ]
)

alder_min, alder_max = st.slider(
    "Vælg alder",
    min_value=0,
    max_value=120,
    value=(1, 120),
    step=1
)


# ---------- FILTRERING ----------

df_filtered = df

if valgAAR == "2025":
    df_filtered = df_filtered[
        df_filtered["Prvt.dato"].dt.year == 2025
    ]

elif valgAAR == "2026":
    df_filtered = df_filtered[
        df_filtered["Prvt.dato"].dt.year == 2026
    ]


df_filtered = df_filtered[
    (df_filtered["Prøvetagning til modtagelse"] >= 1)
    & (df_filtered["Modtagelse til analyse"] >= 1)
]


if valgPRVT_STED == "Begge":
    df_filtered = df_filtered[
        df_filtered["Prvt.stedgeo"].isin([
            "Tages nu",
            "Tages på runde"
        ])
    ]

else:
    df_filtered = df_filtered[
        df_filtered["Prvt.stedgeo"] == valgPRVT_STED
    ]


if valgKVNT_NAVN == "Alle":
    df_filtered = df_filtered[
        df_filtered["Kvnt.navn"].isin([
            "Kreatinin;P",
            "C-reaktivt protein [CRP];P",
            "Leukocytter;B",
            "Fibrin D-Dimer;P"
        ])
    ]

else:
    df_filtered = df_filtered[
        df_filtered["Kvnt.navn"] == valgKVNT_NAVN
    ]


if valgUgedag == "Alle":
    df_filtered = df_filtered[
        df_filtered["UgedagPrvt"].isin([
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
        ])
    ]

else:
    df_filtered = df_filtered[
        df_filtered["UgedagPrvt"] == valgUgedag
    ]



df_filtered = df_filtered.dropna(
    subset=[
        "Pl.prvt_datetime",
        "Prvt_datetime",
        "Modtag_datetime",
        "Analyse_datetime",
        "Godk_datetime"
    ]
)

df_foer_trim = df_filtered.copy()


lower = df_filtered["FlowtidAktuelt_timer"].quantile(0.15)
upper = df_filtered["FlowtidAktuelt_timer"].quantile(0.85)

df_filtered = df_filtered[
    (df_filtered["FlowtidAktuelt_timer"] >= lower)
    & (df_filtered["FlowtidAktuelt_timer"] <= upper)
]



lowerPlan = df_filtered["FlowtidPlanlagt_timer"].quantile(0.05)
upperPlan = df_filtered["FlowtidPlanlagt_timer"].quantile(0.95)

df_filtered = df_filtered[
    (df_filtered["FlowtidPlanlagt_timer"] >= lowerPlan)
    & (df_filtered["FlowtidPlanlagt_timer"] <= upperPlan)
]



df_filtered = df_filtered[
    df_filtered["Alder"].between(alder_min, alder_max)
]


st.dataframe(df_filtered)

# nøgletal for flowtid
st.subheader("Nøgletal for flowtid")

brug_trim = st.checkbox(
    "Brug data trimmet til 5.–95. percentil",
    value=False,
    help=(
        "Trimningen fjerner 10 % af prøverne (de hurtigste og de langsomste). "
        "Det gør P90/P95 og gennemsnit mindre retvisende, så som standard "
        "vises nøgletal på data før trimning."
    ),
)
df_nt = df_filtered if brug_trim else df_foer_trim



def vis_noegletal(titel, kolonne):
    s = df_nt[kolonne].dropna()
    s = s[s >= 0]

    st.markdown(f"**{titel}**")
    if s.empty:
        st.info("Ingen data med de valgte filtre.")
        return

    r1 = st.columns(4)
    r1[0].metric("Median", f"{s.median():.0f} min",
                 help=f"{s.median() / 60:.2f} timer")
    r1[1].metric("Gennemsnit", f"{s.mean():.0f} min",
                 help=f"{s.mean() / 60:.2f} timer")
    r1[2].metric("P90", f"{s.quantile(0.90):.0f} min",
                 help="90 % af prøverne er godkendt inden for denne tid")
    r1[3].metric("P95", f"{s.quantile(0.95):.0f} min",
                 help="95 % af prøverne er godkendt inden for denne tid")


vis_noegletal("Aktuel flowtid (prøvetagning → godkendelse)", "FlowtidAktuelt_min")
vis_noegletal("Planlagt flowtid (planlagt prøvetagning → godkendelse)", "FlowtidPlanlagt_min")

# Hvor meget af forskellen skyldes ventetid på selve prøvetagningen?
vent = df_nt["Planlagt til prøvetagning"].dropna()
vent = vent[vent >= 0]
if not vent.empty:
    st.markdown("**Forsinkelse: planlagt → faktisk prøvetagning**")
    v = st.columns(3)
    v[0].metric("Median", f"{vent.median():.0f} min")
    v[1].metric("Gennemsnit", f"{vent.mean():.0f} min")
    v[2].metric("P90", f"{vent.quantile(0.90):.0f} min")


# =====================================================================
# Indsæt EFTER nøgletals-blokken (efter vis_noegletal(...)-kaldene).
# Bruger df_nt, dvs. samme datagrundlag som nøgletallene
# (trimmet eller ikke trimmet efter dit afkrydsningsfelt).
# =====================================================================

# Hvilken kolonne i data hører til hvilket trin i skemaet?
# Rediger her, hvis I vil have en anden afgrænsning.
TRIN_TABEL = {
    "Blodprøvetagning": "Planlagt til prøvetagning",       # planlagt -> faktisk prøvetagning
    "Transport af prøven": "Prøvetagning til modtagelse",  # prøvetagning -> modtaget i lab
    "Analysetid": "Modtagelse til analyse",                # modtaget -> analyse
    "Blodprøvesvar": "Analyse til godkendelse",            # analyse -> godkendt svar
}

st.subheader("Tid pr. trin")

medregn_neg = st.checkbox(
    "Medregn negative tider",
    value=False,
    help=(
        "Negative tider opstår, når en opgave er udført før det planlagte "
        "tidspunkt. Som standard udelades de, da en negativ varighed ikke "
        "siger noget om, hvor lang tid trinnet tager."
    ),
)

samlet = {}      # cellerne i skemaet: "min / median / maks"
antal = {}       # antal observationer pr. trin
detaljer = []    # separate tal til udvidelsen

for trin, kolonne in TRIN_TABEL.items():
    s = df_nt[kolonne].dropna()
    if not medregn_neg:
        s = s[s >= 0]

    if s.empty:
        samlet[trin] = "–"
        antal[trin] = "0"
        continue

    samlet[trin] = f"{s.min():.0f} / {s.median():.0f} / {s.max():.0f}"
    antal[trin] = f"{len(s):,}".replace(",", ".")
    detaljer.append({
        "Trin": trin,
        "Min": s.min(),
        "Median": s.median(),
        "P95": s.quantile(0.95),
        "Maks": s.max(),
        "Antal": len(s),
    })

skema = pd.DataFrame(
    [samlet, antal],
    index=["SP i tid (min / median / maks, minutter)", "Antal observationer"],
)
st.table(skema)

with st.expander("Vis som separate tal (kan kopieres til rapporten)"):
    if detaljer:
        st.dataframe(
            pd.DataFrame(detaljer).set_index("Trin").round(1),
            use_container_width=True,
        )
    st.caption(
        "Maks er følsom over for ekstreme værdier. P95 er et mere robust "
        "udtryk for en 'lang' tid. Hvis data er trimmet til 15.–85. "
        "percentil, er min og maks de trimmede grænser og ikke de reelle "
        "yderpunkter."
    )



#Månedlig basis
st.subheader("Udvikling pr. måned")

maaned_df = df_filtered.assign(
    Måned=df_filtered["Prvt.dato"].dt.to_period("M").dt.to_timestamp()
)

maaned = (
    maaned_df.groupby("Måned")
    .agg(
        Aktuel_median=("FlowtidAktuelt_min", "median"),
        Planlagt_median=("FlowtidPlanlagt_min", "median"),
        Antal=("FlowtidAktuelt_min", "count"),
    )
    .reset_index()
    .melt("Måned", ["Aktuel_median", "Planlagt_median"],
          var_name="Serie", value_name="Minutter")
)

trend = alt.Chart(maaned).mark_line(point=True).encode(
    x=alt.X("Måned:T", title=None, axis=alt.Axis(format="%b %y")),
    y=alt.Y("Minutter:Q", title="Minutter"),
    color=alt.Color("Serie:N", legend=alt.Legend(orient="bottom", title=None)),
    tooltip=["Serie", alt.Tooltip("Måned:T", format="%b %Y"),
             alt.Tooltip("Minutter:Q", format=".0f")],
).properties(height=300)

st.altair_chart(trend, use_container_width=True)


# ---------- ANTAL ANALYSER PER UGEDAG ----------

st.write("Antal analyser per ugedag")

ugedags_raekkefoelge = [
    "Monday", "Tuesday", "Wednesday", "Thursday",
    "Friday", "Saturday", "Sunday"
]

sorteret_counts = (
    df_filtered["UgedagPrvt"]
    .value_counts()
    .reindex(ugedags_raekkefoelge, fill_value=0)
)

st.bar_chart(
    sorteret_counts,
    use_container_width=True,
    sort=False
)


# ---------- PLANLAGT PRØVETAGNING ----------

st.write("Planlagt prøvetagning fordelt på døgnet")

time_intervals = [
    "00-01", "01-02", "02-03", "03-04", "04-05", "05-06",
    "06-07", "07-08", "08-09", "09-10", "10-11", "11-12",
    "12-13", "13-14", "14-15", "15-16", "16-17", "17-18",
    "18-19", "19-20", "20-21", "21-22", "22-23", "23-24"
]

interval_counts = (
    df_filtered["Pl.prvt.kl.interval"]
    .value_counts()
    .reindex(time_intervals, fill_value=0)
    .reset_index()
)

interval_counts.columns = ["Tidsinterval", "Antal"]

st.bar_chart(
    interval_counts,
    x="Tidsinterval",
    y="Antal",
    use_container_width=True
)


# ---------- PRØVETAGNING ----------

st.write("Prøvetagning fordelt på døgnet")

interval_counts_2 = (
    df_filtered["Prvt.kl.interval"]
    .value_counts()
    .reindex(time_intervals, fill_value=0)
    .reset_index()
)

interval_counts_2.columns = ["Tidsinterval", "Antal"]

st.bar_chart(
    interval_counts_2,
    x="Tidsinterval",
    y="Antal",
    use_container_width=True
)


# ---------- UNIKE RKV-NUMRE PER DAG ----------

st.write("Antal patienter/bestillinger pr. dag")

df_unikke_rkv = (
    df_filtered
    .dropna(subset=["Prvt.dato", "Rkv.nr."])
    .drop_duplicates(subset=["Rkv.nr."])
)

rkv_pr_dag = (
    df_unikke_rkv
    .groupby("Prvt.dato", observed=True)
    .agg(Antal=("Rkv.nr.", "nunique"))
    .reset_index()
)

rkv_pr_dag.columns = ["Dato", "Antal"]

st.metric(
    "Gennemsnitligt antal patienter/bestillinger pr. dag",
    f"{rkv_pr_dag['Antal'].mean():.1f}",
)

st.bar_chart(
    rkv_pr_dag,
    x="Dato",
    y="Antal",
    use_container_width=True
)


# ---------- NORMALFORDELING: PRØVETAGNING TIL MODTAGELSE ----------

st.write(
    "Normalfordelingsplot af Tids difference fra prøvetagning til modtagelse"
)

mu1 = df_filtered["Prøvetagning til modtagelse"].mean()
std1 = df_filtered["Prøvetagning til modtagelse"].std()

fig, ax = plt.subplots()

x = np.linspace(mu1 - 4 * std1, mu1 + 4 * std1, 300)
p = norm.pdf(x, loc=mu1, scale=std1)

ax.plot(
    x,
    p,
    color="crimson",
    linewidth=2,
    label=f"Normalfordeling\n(μ = {mu1:.2f}, σ = {std1:.2f})",
)

ax.set_title("PRVT kl -> modtag kl", fontsize=14)
ax.set_xlabel("Tidsforskel (minutter)", fontsize=12)
ax.set_ylabel("Tæthed (Density)", fontsize=12)
ax.legend()
ax.grid(axis="y", linestyle="--", alpha=0.7)

st.pyplot(fig)


# ---------- NORMALFORDELING: MODTAGELSE TIL ANALYSE ----------

st.write(
    "Normalfordelingsplot af Tids difference fra Modtagelse til Analyse"
)

mu2 = df_filtered["Modtagelse til analyse"].mean()
std2 = df_filtered["Modtagelse til analyse"].std()

fig2, ax2 = plt.subplots()

x2 = np.linspace(mu2 - 4 * std2, mu2 + 4 * std2, 300)
p2 = norm.pdf(x2, loc=mu2, scale=std2)

ax2.plot(
    x2,
    p2,
    color="crimson",
    linewidth=2,
    label=f"Normalfordeling\n(μ = {mu2:.2f}, σ = {std2:.2f})",
)

ax2.set_title("modtag kl -> analyse kl", fontsize=14)
ax2.set_xlabel("Tidsforskel (minutter)", fontsize=12)
ax2.set_ylabel("Tæthed (Density)", fontsize=12)
ax2.legend()
ax2.grid(axis="y", linestyle="--", alpha=0.7)

st.pyplot(fig2)


# ---------- GENNEMSNITLIG TID PR. DELTRIN ----------

st.subheader("Gennemsnitlig tid pr. deltrin")

trin_cols = [
    "Planlagt til prøvetagning",
    "Prøvetagning til modtagelse",
    "Modtagelse til analyse",
    "Analyse til godkendelse"
]

gennemsnit = df_filtered[trin_cols].mean() / 60

fig_steps, ax_steps = plt.subplots()

ax_steps.barh(
    gennemsnit.index,
    gennemsnit.values,
    color="seagreen"
)

ax_steps.set_xlabel("Gennemsnitlig tid (timer)")
ax_steps.set_title("Hvor lang tid bruges i hvert trin?")
ax_steps.grid(axis="x", linestyle="--", alpha=0.5)

st.pyplot(fig_steps)


# ---------- FULD FORLØB ----------

st.subheader("Fuld forløb. tid Prøvetagning til godkendelse")

flowtid = df_filtered["FlowtidAktuelt_timer"].dropna()

fig3, ax3 = plt.subplots()

ax3.hist(
    flowtid,
    bins=20,
    color="steelblue",
    edgecolor="white"
)

ax3.set_xlabel("Tid fra prøvetagning til godkendelse (timer)")
ax3.set_ylabel("Antal prøver")
ax3.set_title("Fordeling af Flowtid")
ax3.grid(axis="y", linestyle="--", alpha=0.5)

st.pyplot(fig3)


st.subheader("Fuld forløb. tid Planlagt Prøvetagning til godkendelse")

flowtid = df_filtered["FlowtidPlanlagt_timer"].dropna()

fig4, ax4 = plt.subplots()

ax4.hist(
    flowtid,
    bins=20,
    color="steelblue",
    edgecolor="white"
)

ax4.set_xlabel("Tid fra prøvetagning til godkendelse (timer)")
ax4.set_ylabel("Antal prøver")
ax4.set_title("Fordeling af Flowtid")
ax4.grid(axis="y", linestyle="--", alpha=0.5)

st.pyplot(fig4)


# ---------- INTERESSENTANALYSE ----------

st.title("Interessentanalyse – AKA")

DATA = [
    {
        "Interessent": "Cheflæge for AKA",
        "Rolle i projektet": (
            "Beslutningstager, giver adgang til afdelingen "
            "og vurderer løsningsforslag"
        ),
        "Indflydelse": 5,
        "Interesse": 5,
        "Prioritet": "Meget høj",
        "Håndtering": (
            "Tæt dialog, løbende status, inddrages i valg "
            "og validering af løsning"
        ),
    },
    {
        "Interessent": "Overbioanalytiker",
        "Rolle i projektet": (
            "Ekspert i laboratoriets arbejdsgange, svartider og flaskehalse"
        ),
        "Indflydelse": 5,
        "Interesse": 5,
        "Prioritet": "Meget høj",
        "Håndtering": (
            "Nøgleinformant, inddrages aktivt i kortlægning og design"
        ),
    },
    {
        "Interessent": "Sygeplejersker på AKA",
        "Rolle i projektet": (
            "Udfører prøvetagning og patientkoordinering; "
            "kender daglig praksis"
        ),
        "Indflydelse": 4,
        "Interesse": 5,
        "Prioritet": "Høj",
        "Håndtering": (
            "Interviews og observationer; deres arbejdsbyrde "
            "og praktiske muligheder skal respekteres"
        ),
    },
    {
        "Interessent": "Bioanalytikere",
        "Rolle i projektet": (
            "Udfører analyse, validering og frigivelse af svar"
        ),
        "Indflydelse": 4,
        "Interesse": 4,
        "Prioritet": "Høj",
        "Håndtering": (
            "Interview og proceskortlægning; inddrages "
            "ved ændringer i laboratorieflow"
        ),
    },
    {
        "Interessent": "Læger på AKA",
        "Rolle i projektet": (
            "Bruger blodprøvesvar til klinisk beslutningstagning"
        ),
        "Indflydelse": 4,
        "Interesse": 4,
        "Prioritet": "Høj",
        "Håndtering": (
            "Kort interview eller spørgeskema; sikrer at løsningen "
            "understøtter klinisk praksis"
        ),
    },
    {
        "Interessent": "Patienter",
        "Rolle i projektet": (
            "Direkte påvirket af ventetid, opholdstid og behandlingsforløb"
        ),
        "Indflydelse": 2,
        "Interesse": 5,
        "Prioritet": "Mellem",
        "Håndtering": (
            "Repræsenteres gennem anonymiserede tidsdata og observationer; "
            "ingen direkte belastende inddragelse"
        ),
    },
    {
        "Interessent": "Afdelingsledelse / sygehusledelse",
        "Rolle i projektet": (
            "Godkender ressourcebrug og eventuel implementering"
        ),
        "Indflydelse": 5,
        "Interesse": 3,
        "Prioritet": "Høj",
        "Håndtering": (
            "Informeres via kontaktperson og slutrapport; "
            "løsning skal være ressourceneutral"
        ),
    },
    {
        "Interessent": "Laboratorieledelse",
        "Rolle i projektet": (
            "Ansvarlig for kapacitet, bemanding og kvalitet "
            "i analyseenheden"
        ),
        "Indflydelse": 4,
        "Interesse": 4,
        "Prioritet": "Høj",
        "Håndtering": (
            "Samarbejde gennem overbioanalytiker; "
            "informeres om anbefalinger"
        ),
    },
    {
        "Interessent": "IT / laboratorieinformationssystem",
        "Rolle i projektet": (
            "Leverer eller begrænser adgang til tidsstempler og data"
        ),
        "Indflydelse": 3,
        "Interesse": 2,
        "Prioritet": "Mellem",
        "Håndtering": (
            "Kun kontakt ved dataproblemer eller behov "
            "for ny dataudtrækning"
        ),
    },
]


st.subheader("Interessenttabel")

edited = st.data_editor(
    pd.DataFrame(DATA),
    key="interessent_editor",
    hide_index=True,
    use_container_width=True,
    height=460,
    column_config={
        "Interessent": st.column_config.TextColumn(
            "Interessent",
            width="medium",
            required=True
        ),
        "Rolle i projektet": st.column_config.TextColumn(
            "Rolle i projektet",
            width="large"
        ),
        "Indflydelse": st.column_config.NumberColumn(
            "Indflydelse (1–5)",
            min_value=1,
            max_value=5,
            step=1,
            required=True,
        ),
        "Interesse": st.column_config.NumberColumn(
            "Interesse (1–5)",
            min_value=1,
            max_value=5,
            step=1,
            required=True,
        ),
        "Prioritet": st.column_config.SelectboxColumn(
            "Prioritet",
            options=["Lav", "Mellem", "Høj", "Meget høj"],
            required=True,
        ),
        "Håndtering": st.column_config.TextColumn(
            "Håndtering",
            width="large"
        ),
    },
)


st.subheader("Filtrér visningen")

selected_priorities = st.multiselect(
    "Vis prioriteter",
    options=["Lav", "Mellem", "Høj", "Meget høj"],
    default=["Lav", "Mellem", "Høj", "Meget høj"],
)

filtered = edited[
    edited["Prioritet"].isin(selected_priorities)
].copy()


col1, col2, col3 = st.columns(3)

col1.metric("Interessenter i visningen", len(filtered))

col2.metric(
    "Meget høj prioritet",
    int(filtered["Prioritet"].eq("Meget høj").sum()),
)

col3.metric(
    "Høj prioritet",
    int(filtered["Prioritet"].eq("Høj").sum()),
)


st.subheader("Indflydelse–interesse-matrix")

st.caption(
    "I denne visning regnes 4–5 som høj og 1–3 som lavere. "
    "Opdelingen er et visuelt hjælpemiddel, ikke en beregning af prioritet. "
    "Interessenter med samme koordinater samles i ét punkt."
)


if filtered.empty:
    st.info("Ingen interessenter matcher det valgte filter.")

else:
    plot_data = filtered.copy()

    plot_data["GroupSize"] = (
        plot_data
        .groupby(["Interesse", "Indflydelse"])["Interessent"]
        .transform("size")
    )

    plot_data["LabelIndex"] = (
        plot_data
        .groupby(["Interesse", "Indflydelse"])
        .cumcount()
    )

    plot_data["LabelY"] = (
        plot_data["Indflydelse"]
        + (
            (plot_data["GroupSize"] - 1) / 2
            - plot_data["LabelIndex"]
        ) * 0.22
    )

    quadrants = pd.DataFrame([
        {
            "x1": 0.5, "x2": 3.5, "y1": 3.5, "y2": 5.5,
            "Farve": "#fff0ce",
        },
        {
            "x1": 3.5, "x2": 5.5, "y1": 3.5, "y2": 5.5,
            "Farve": "#dcefe1",
        },
        {
            "x1": 0.5, "x2": 3.5, "y1": 0.5, "y2": 3.5,
            "Farve": "#eeeeee",
        },
        {
            "x1": 3.5, "x2": 5.5, "y1": 0.5, "y2": 3.5,
            "Farve": "#deebf7",
        },
    ])

    background = alt.Chart(quadrants).mark_rect(
        opacity=0.65
    ).encode(
        x=alt.X(
            "x1:Q",
            title="Interesse",
            scale=alt.Scale(domain=[0.5, 5.5]),
            axis=alt.Axis(values=[1, 2, 3, 4, 5]),
        ),
        x2="x2:Q",
        y=alt.Y(
            "y1:Q",
            title="Indflydelse",
            scale=alt.Scale(domain=[0.5, 5.5]),
            axis=alt.Axis(values=[1, 2, 3, 4, 5]),
        ),
        y2="y2:Q",
        color=alt.Color("Farve:N", scale=None, legend=None),
    )

    labels = alt.Chart(plot_data).mark_text(
        align="center",
        baseline="middle",
        fontSize=12,
        fontWeight="bold",
        color="#17324d",
    ).encode(
        x=alt.X("Interesse:Q", title="Interesse"),
        y=alt.Y("LabelY:Q", title="Indflydelse"),
        text="Interessent:N",
        tooltip=[
            alt.Tooltip("Interessent:N", title="Interessent"),
            alt.Tooltip("Interesse:Q", title="Interesse"),
            alt.Tooltip("Indflydelse:Q", title="Indflydelse"),
            alt.Tooltip("Prioritet:N", title="Prioritet"),
            alt.Tooltip("Håndtering:N", title="Håndtering"),
        ],
    )

    chart = (background + labels).properties(height=550)

    st.altair_chart(chart, use_container_width=True)

    st.caption(
        "Tallet i hvert punkt viser antal interessenter. "
        "Hold musen over punktet for at se navnene."
    )

    with st.expander("Se roller og håndtering uden afkortet tabeltekst"):
        for _, row in filtered.iterrows():
            st.subheader(row["Interessent"])
            st.write("Rolle:", row["Rolle i projektet"])
            st.write(
                f"Indflydelse: {row['Indflydelse']} · "
                f"Interesse: {row['Interesse']} · "
                f"Prioritet: {row['Prioritet']}"
            )
            st.write("Håndtering:", row["Håndtering"])
            
            
            
st.title("FlowIT – mockup")
vis_flowit_mockup()