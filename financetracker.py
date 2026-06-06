import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime, date
import calendar

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Budget Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Mono:wght@400;500&family=DM+Sans:wght@300;400;500;600&display=swap');

:root {
    --bg:        #0f0f11;
    --surface:   #1a1a1f;
    --border:    #2a2a32;
    --accent:    #c8f562;
    --accent2:   #6c9aff;
    --danger:    #ff6b6b;
    --muted:     #6b6b7a;
    --text:      #f0f0f5;
    --text-dim:  #a0a0b0;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: var(--bg) !important;
    color: var(--text) !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] * { color: var(--text) !important; }

/* Metric cards */
[data-testid="metric-container"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.2rem 1.4rem;
}
[data-testid="stMetricLabel"]  { color: var(--text-dim) !important; font-size: 0.78rem; letter-spacing: .08em; text-transform: uppercase; }
[data-testid="stMetricValue"]  { color: var(--text) !important; font-family: 'DM Serif Display', serif; font-size: 2rem !important; }
[data-testid="stMetricDelta"]  { font-family: 'DM Mono', monospace; font-size: 0.82rem; }

/* Headers */
h1, h2, h3 { font-family: 'DM Serif Display', serif !important; }
h1 { color: var(--accent) !important; }

/* Buttons */
.stButton > button {
    background: var(--accent) !important;
    color: #0f0f11 !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-family: 'DM Sans', sans-serif !important;
    padding: 0.5rem 1.4rem !important;
    transition: opacity 0.2s;
}
.stButton > button:hover { opacity: 0.85; }

/* Inputs */
.stTextInput input, .stNumberInput input, .stSelectbox select,
.stDateInput input, .stTextArea textarea {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
}

/* DataTable */
.stDataFrame { border-radius: 12px; overflow: hidden; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] { background: var(--surface); border-radius: 12px; border: 1px solid var(--border); padding: 4px; }
.stTabs [data-baseweb="tab"] { color: var(--muted) !important; border-radius: 10px; font-weight: 500; }
.stTabs [aria-selected="true"] { background: var(--accent) !important; color: #0f0f11 !important; }

/* Progress bar */
.stProgress > div > div { background: var(--accent) !important; border-radius: 8px; }

/* Divider */
hr { border-color: var(--border) !important; }

/* Tag badge */
.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-family: 'DM Mono', monospace;
    font-weight: 500;
}

/* Success/warning inline */
.ok   { color: var(--accent); }
.warn { color: #f5a623; }
.bad  { color: var(--danger); }

/* Card wrapper */
.card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 1rem;
}
</style>
""", unsafe_allow_html=True)

# ── Data persistence ────────────────────────────────────────────────────────────
DATA_FILE = "budget_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {
        "transactions": [],
        "budgets": {},
        "monthly_income": 0.0,
    }

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2, default=str)

if "data" not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data

CATEGORIES = [
    "🏠 Housing", "🍔 Food & Dining", "🚗 Transport", "💊 Health",
    "🎮 Entertainment", "🛍 Shopping", "📚 Education", "✈️ Travel",
    "💡 Utilities", "💸 Savings", "📦 Other",
]

# ── Helpers ─────────────────────────────────────────────────────────────────────
def get_transactions_df():
    if not data["transactions"]:
        return pd.DataFrame(columns=["date","description","category","amount","type"])
    df = pd.DataFrame(data["transactions"])
    df["date"] = pd.to_datetime(df["date"])
    df["amount"] = df["amount"].astype(float)
    return df

def month_filter(df, yr, mo):
    return df[(df["date"].dt.year == yr) & (df["date"].dt.month == mo)]

def fmt(n):
    return f"PKR {n:,.0f}"

# ── Sidebar ─────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 💰 Budget Tracker")
    st.markdown("---")

    now = datetime.now()
    years  = list(range(now.year - 2, now.year + 2))
    months = list(range(1, 13))

    sel_year  = st.selectbox("Year",  years,  index=years.index(now.year))
    sel_month = st.selectbox("Month", months, index=now.month - 1,
                             format_func=lambda m: calendar.month_name[m])

    st.markdown("---")
    st.markdown("### Monthly Income")
    income_input = st.number_input(
        "Set income (PKR)", min_value=0.0,
        value=float(data["monthly_income"]), step=1000.0, format="%.0f"
    )
    if st.button("💾 Save Income"):
        data["monthly_income"] = income_input
        save_data(data)
        st.success("Saved!")

    st.markdown("---")
    st.caption("Data stored locally in `budget_data.json`")

# ── Main tabs ───────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard", "➕ Add Transaction", "🎯 Budgets", "📋 History"])

# ─── TAB 1: Dashboard ──────────────────────────────────────────────────────────
with tab1:
    st.markdown(f"# {calendar.month_name[sel_month]} {sel_year} — Overview")

    df = get_transactions_df()
    mdf = month_filter(df, sel_year, sel_month) if not df.empty else pd.DataFrame()

    income   = float(data["monthly_income"])
    expenses = float(mdf[mdf["type"] == "expense"]["amount"].sum()) if not mdf.empty else 0.0
    savings_tx = float(mdf[mdf["type"] == "income"]["amount"].sum()) if not mdf.empty else 0.0
    total_in = income + savings_tx
    balance  = total_in - expenses
    savings_rate = (balance / total_in * 100) if total_in > 0 else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Income",  fmt(total_in))
    c2.metric("Total Expenses", fmt(expenses),  delta=f"-{fmt(expenses)}", delta_color="inverse")
    c3.metric("Balance",        fmt(balance),   delta=f"{balance/total_in*100:.1f}% saved" if total_in else "N/A")
    c4.metric("Savings Rate",   f"{savings_rate:.1f}%")

    st.markdown("---")

    if not mdf.empty and expenses > 0:
        exp_df = mdf[mdf["type"] == "expense"]

        col_l, col_r = st.columns([1.6, 1])

        with col_l:
            st.markdown("### Spending by Category")
            cat_summary = (
                exp_df.groupby("category")["amount"]
                .sum().sort_values(ascending=False).reset_index()
            )
            cat_summary.columns = ["Category", "Spent"]

            for _, row in cat_summary.iterrows():
                pct = row["Spent"] / expenses * 100
                budget_limit = data["budgets"].get(row["Category"], 0)
                over = budget_limit > 0 and row["Spent"] > budget_limit

                col_a, col_b, col_c = st.columns([2, 1, 1])
                col_a.write(f"**{row['Category']}**")
                col_b.write(fmt(row["Spent"]))
                col_c.write(f"{'🔴' if over else '🟢'} {pct:.1f}%")
                st.progress(min(pct / 100, 1.0))

        with col_r:
            st.markdown("### Budget vs Actual")
            budgets = data.get("budgets", {})
            if budgets:
                for cat, limit in budgets.items():
                    spent = float(exp_df[exp_df["category"] == cat]["amount"].sum())
                    ratio = spent / limit if limit > 0 else 0
                    status = "🔴 Over" if ratio > 1 else ("🟡 Near" if ratio > 0.8 else "🟢 OK")
                    st.markdown(f"**{cat}**")
                    st.caption(f"{fmt(spent)} / {fmt(limit)} — {status}")
                    st.progress(min(ratio, 1.0))
            else:
                st.info("Set budgets in the 🎯 Budgets tab.")

        st.markdown("---")
        st.markdown("### Daily Spending Trend")
        daily = (
            exp_df.groupby(exp_df["date"].dt.date)["amount"]
            .sum().reset_index()
        )
        daily.columns = ["Date", "Amount"]
        st.line_chart(daily.set_index("Date"), use_container_width=True, color="#c8f562")

    else:
        st.info("No expense transactions found for this month. Add some in ➕ Add Transaction.")

# ─── TAB 2: Add Transaction ────────────────────────────────────────────────────
with tab2:
    st.markdown("# Add Transaction")

    col1, col2 = st.columns(2)
    with col1:
        tx_type = st.selectbox("Type", ["expense", "income"])
        tx_date = st.date_input("Date", value=date.today())
        tx_desc = st.text_input("Description", placeholder="e.g. Grocery run at Imtiaz")
    with col2:
        tx_cat  = st.selectbox("Category", CATEGORIES)
        tx_amt  = st.number_input("Amount (PKR)", min_value=0.0, step=100.0, format="%.0f")
        tx_note = st.text_area("Note (optional)", placeholder="Any extra details...", height=100)

    if st.button("➕ Add Transaction"):
        if tx_desc.strip() == "":
            st.error("Please enter a description.")
        elif tx_amt <= 0:
            st.error("Amount must be greater than 0.")
        else:
            data["transactions"].append({
                "date":        str(tx_date),
                "description": tx_desc.strip(),
                "category":    tx_cat,
                "amount":      tx_amt,
                "type":        tx_type,
                "note":        tx_note.strip(),
            })
            save_data(data)
            st.success(f"✅ {tx_type.capitalize()} of {fmt(tx_amt)} added!")
            st.balloons()

# ─── TAB 3: Budgets ────────────────────────────────────────────────────────────
with tab3:
    st.markdown("# Set Monthly Budgets")
    st.caption("Define how much you plan to spend per category each month.")

    budgets = data.get("budgets", {})
    updated = False

    cols = st.columns(2)
    for i, cat in enumerate(CATEGORIES):
        with cols[i % 2]:
            current = budgets.get(cat, 0.0)
            new_val = st.number_input(
                cat, min_value=0.0, value=float(current),
                step=500.0, format="%.0f", key=f"budget_{cat}"
            )
            if new_val != current:
                budgets[cat] = new_val
                updated = True

    if st.button("💾 Save Budgets"):
        data["budgets"] = {k: v for k, v in budgets.items() if v > 0}
        save_data(data)
        st.success("✅ Budgets saved!")

# ─── TAB 4: History ────────────────────────────────────────────────────────────
with tab4:
    st.markdown("# Transaction History")

    df = get_transactions_df()
    if df.empty:
        st.info("No transactions yet.")
    else:
        mdf_all = month_filter(df, sel_year, sel_month)

        col_f1, col_f2 = st.columns(2)
        filter_type = col_f1.selectbox("Filter by type", ["All", "expense", "income"])
        filter_cat  = col_f2.selectbox("Filter by category", ["All"] + CATEGORIES)

        view = mdf_all.copy() if not mdf_all.empty else df.copy()
        if filter_type != "All":
            view = view[view["type"] == filter_type]
        if filter_cat != "All":
            view = view[view["category"] == filter_cat]

        view = view.sort_values("date", ascending=False)
        view["date"] = view["date"].dt.strftime("%d %b %Y")
        view["amount"] = view["amount"].apply(lambda x: f"PKR {x:,.0f}")

        st.dataframe(
            view[["date", "description", "category", "type", "amount"]],
            use_container_width=True, hide_index=True
        )

        st.markdown("---")
        st.markdown("### Delete a Transaction")
        if not df.empty:
            tx_labels = [
                f"{t['date']} | {t['description']} | PKR {float(t['amount']):,.0f}"
                for t in data["transactions"]
            ]
            to_delete = st.selectbox("Select transaction to delete", ["— select —"] + tx_labels)
            if st.button("🗑️ Delete Selected") and to_delete != "— select —":
                idx = tx_labels.index(to_delete)
                data["transactions"].pop(idx)
                save_data(data)
                st.success("Transaction deleted.")
                st.rerun()

        # Export
        st.markdown("---")
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Export all as CSV", csv, "transactions.csv", "text/csv")