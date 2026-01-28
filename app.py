import streamlit as st
import pandas as pd
from datetime import datetime
import os

# ---------------------------
# APP CONFIG
# ---------------------------
st.set_page_config(page_title="Trading Discipline System", layout="wide")

# ---------------------------
# SESSION STATE INIT
# ---------------------------
if "consecutive_losses" not in st.session_state:
    st.session_state.consecutive_losses = 0

if "trade_count" not in st.session_state:
    st.session_state.trade_count = 0

if "trading_locked" not in st.session_state:
    st.session_state.trading_locked = False

# ---------------------------
# USER INPUT: ACCOUNT SETTINGS
# ---------------------------
st.sidebar.header("⚙️ Account Settings")
account_balance = st.sidebar.number_input("Account Balance ($)", value=50.0, step=1.0)
max_risk = st.sidebar.number_input("Max Risk per Trade ($)", value=0.50, step=0.05)

# Survival lock
ACCOUNT_STOP_LEVEL = 25

# ---------------------------
# SURVIVAL LOCK LOGIC
# ---------------------------
if account_balance <= ACCOUNT_STOP_LEVEL:
    st.session_state.trading_locked = True

if st.session_state.consecutive_losses >= 3:
    st.session_state.trading_locked = True

# ---------------------------
# HEADER
# ---------------------------
st.title("💎 Trading Discipline System")
st.caption("Manual checklist + decision engine + survival protection")

# ---------------------------
# LOCK STATUS
# ---------------------------
if st.session_state.trading_locked:
    st.error("🔒 TRADING LOCKED — Survival rules triggered")
else:
    st.success("🟢 Trading Enabled")

# ---------------------------
# MAIN CHECKLIST UI
# ---------------------------
st.header("🎯 Pre-Trade Checklist")

col1, col2, col3 = st.columns(3)

# ---- A. HTF BIAS ----
with col1:
    st.subheader("🔹 A. HTF Bias")
    htf_zone = st.checkbox("H1/M30 zone marked")
    htf_reaction = st.checkbox("Price reacting from zone")
    htf_trend = st.checkbox("Trend/momentum agrees")

    htf_valid = htf_zone and htf_reaction and htf_trend

    st.markdown("🟢 **VALID**" if htf_valid else "🔴 **INVALID**")

# ---- B. ENTRY ----
with col2:
    st.subheader("🔹 B. Entry Confirmation")
    entry_reject = st.checkbox("Clear rejection")
    entry_bos = st.checkbox("Break of structure")
    entry_pullback = st.checkbox("Pullback respected")

    entry_valid = entry_reject and entry_bos and entry_pullback

    st.markdown("🟢 **VALID**" if entry_valid else "🔴 **INVALID**")

# ---- C. RISK & SL ----
with col3:
    st.subheader("🔹 C. Risk & Stop-Loss")
    sl_valid = st.checkbox("SL beyond structure / zone")
    risk_amount = st.number_input("Planned $ Risk", value=0.30, step=0.05)

    risk_valid = sl_valid and (risk_amount <= max_risk)

    st.markdown("🟢 **VALID**" if risk_valid else "🔴 **INVALID**")

# ---------------------------
# TP & EXECUTION
# ---------------------------
col4, col5 = st.columns(2)

with col4:
    st.subheader("🔹 D. Take-Profit")
    tp_structure = st.checkbox("TP at structure / zone")
    rr_valid = st.checkbox("RR ≥ 1:1.5")

    tp_valid = tp_structure and rr_valid
    st.markdown("🟢 **VALID**" if tp_valid else "🔴 **INVALID**")

with col5:
    st.subheader("🔹 E. Execution Commitment")
    exec_no_hesitation = st.checkbox("No hesitation")
    exec_sl_tp_set = st.checkbox("SL & TP set immediately")
    exec_no_move = st.checkbox("No SL widening / early close")

    execution_valid = exec_no_hesitation and exec_sl_tp_set and exec_no_move
    st.markdown("🟢 **VALID**" if execution_valid else "🔴 **INVALID**")

# ---------------------------
# EMOTIONAL CHECK
# ---------------------------
st.subheader("🔹 F. Emotional Check")
emotion_ok = st.checkbox("If SL hits, I will be calm")
st.markdown("🟢 **VALID**" if emotion_ok else "🔴 **INVALID**")

# ---------------------------
# 🧠 TRADE GATE LOGIC
# ---------------------------
trade_allowed = (
    htf_valid
    and entry_valid
    and risk_valid
    and tp_valid
    and execution_valid
    and emotion_ok
    and not st.session_state.trading_locked
)

st.divider()

if trade_allowed:
    st.success("✅ TRADE ALLOWED — Execute your plan")
else:
    st.error("❌ TRADE BLOCKED — Fix rule violations")

# ---------------------------
# 📝 JOURNALING SECTION
# ---------------------------
st.header("📝 Post-Trade Journal")

journal_file = "trade_journal.csv"

with st.form("journal_form"):
    st.subheader("Trade Review")

    result = st.selectbox("Trade Result", ["Win", "Loss"])
    rules_followed = st.selectbox("Rules Followed?", ["Yes", "No"])
    interference = st.selectbox("Mid-Trade Interference?", ["No", "Yes"])
    emotion_entry = st.slider("Emotion at Entry (1 = calm)", 1, 5, 3)
    emotion_drawdown = st.slider("Emotion in Drawdown", 1, 5, 3)

    submitted = st.form_submit_button("Save Trade")

    if submitted:
        # Update survival stats
        st.session_state.trade_count += 1

        if result == "Loss":
            st.session_state.consecutive_losses += 1
        else:
            st.session_state.consecutive_losses = 0

        trade_quality = "CLEAN" if (rules_followed == "Yes" and interference == "No") else "VIOLATION"

        row = {
            "Date": datetime.now(),
            "Result": result,
            "Trade Quality": trade_quality,
            "Rules Followed": rules_followed,
            "Interference": interference,
            "Emotion Entry": emotion_entry,
            "Emotion Drawdown": emotion_drawdown
        }

        df = pd.DataFrame([row])

        if os.path.exists(journal_file):
            df.to_csv(journal_file, mode="a", header=False, index=False)
        else:
            df.to_csv(journal_file, index=False)

        st.success("📘 Trade journaled successfully")

# ---------------------------
# 📊 STATS
# ---------------------------
st.header("📊 Survival Stats")
st.metric("Total Trades", st.session_state.trade_count)
st.metric("Consecutive Losses", st.session_state.consecutive_losses)

if os.path.exists(journal_file):
    st.subheader("Journal History")
    st.dataframe(pd.read_csv(journal_file))
