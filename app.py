"""
app.py — DevOps Deployment Tracker (Streamlit UI)
Run with:  streamlit run app.py
"""
import os
import pandas as pd
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
from db import (
    init_db, add_document, get_all_documents, delete_document,
    init_tasks_table, get_all_tasks,
    init_deployments_table, get_all_deployments, insert_deployment, delete_deployment,
)

load_dotenv()
init_db()
init_tasks_table()
init_deployments_table()

# Seed demo data on first run (keeps the app useful on cloud hosting after restarts)
if not get_all_deployments():
    _demo = [
        ("API Gateway",          "v2.1.0", "Production", "Alice",   "2024-01-01", "No",  "Success", 0,  "Smooth rollout"),
        ("Auth Service",         "v1.4.2", "Production", "Bob",     "2024-01-03", "No",  "Success", 0,  "Token refresh fix"),
        ("Payment Service",      "v3.0.1", "Staging",    "Alice",   "2024-01-05", "Yes", "Failed",  15, "DB timeout - rolled back"),
        ("Frontend App",         "v5.2.0", "Production", "Charlie", "2024-01-07", "No",  "Success", 0,  "New dashboard UI"),
        ("Notification Service", "v1.1.0", "Dev",        "Bob",     "2024-01-10", "No",  "Success", 0,  "Email template update"),
        ("Database Migration",   "v1.0.0", "Production", "Alice",   "2024-01-12", "No",  "Success", 5,  "Schema migration v12"),
        ("API Gateway",          "v2.1.1", "Production", "Charlie", "2024-01-15", "No",  "Success", 0,  "Hotfix for rate limiting"),
        ("Auth Service",         "v1.4.3", "Staging",    "Bob",     "2024-01-17", "Yes", "Failed",  20, "Config error - rolled back"),
        ("Inventory Service",    "v2.0.0", "Production", "Alice",   "2024-01-20", "No",  "Success", 0,  "Stock sync improved"),
        ("Frontend App",         "v5.3.0", "Dev",        "Charlie", "2024-01-22", "No",  "Success", 0,  "Dark mode added"),
        ("Payment Service",      "v3.0.2", "Production", "Bob",     "2024-01-25", "No",  "Success", 2,  "Retry logic fix"),
        ("Reporting Service",    "v1.2.0", "Staging",    "Alice",   "2024-01-28", "No",  "Success", 0,  "Q1 report added"),
    ]
    for row in _demo:
        insert_deployment(*row)

st.set_page_config(page_title="DevOps Deployment Tracker", page_icon="🚀", layout="wide")

st.markdown("""
<style>
.progress-bar-wrap{background:#2a2a3e;border-radius:8px;height:12px;width:100%;}
.progress-bar-fill{height:12px;border-radius:8px;}
.badge-success{background:#16a34a33;color:#4ade80;padding:2px 10px;border-radius:20px;font-size:12px;font-weight:600;}
.badge-failed {background:#dc262633;color:#f87171;padding:2px 10px;border-radius:20px;font-size:12px;font-weight:600;}
.badge-prod   {background:#7c3aed33;color:#c084fc;padding:2px 10px;border-radius:20px;font-size:12px;}
.badge-stag   {background:#ca8a0433;color:#facc15;padding:2px 10px;border-radius:20px;font-size:12px;}
.badge-dev    {background:#0369a133;color:#38bdf8;padding:2px 10px;border-radius:20px;font-size:12px;}
</style>
""", unsafe_allow_html=True)

st.title("🚀 DevOps Deployment Tracker")

# ---------------------------------------------------------------------------
# Sidebar — Add Deployment Manually
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("➕ Log a Deployment")
    with st.form("add_dep_form", clear_on_submit=True):
        s_service  = st.text_input("Service Name")
        s_version  = st.text_input("Version", placeholder="v1.0.0")
        s_env      = st.selectbox("Environment", ["Production", "Staging", "Dev"])
        s_by       = st.text_input("Deployed By")
        s_date     = st.date_input("Deploy Date")
        s_status   = st.selectbox("Status", ["Success", "Failed"])
        s_rollback = st.selectbox("Rollback?", ["No", "Yes"])
        s_downtime = st.number_input("Downtime (mins)", min_value=0, step=1, value=0)
        s_notes    = st.text_area("Notes", height=80)
        if st.form_submit_button("✅ Log Deployment"):
            if s_service.strip():
                insert_deployment(
                    service_name  = s_service.strip(),
                    version       = s_version.strip() or None,
                    environment   = s_env,
                    deployed_by   = s_by.strip() or None,
                    deploy_date   = str(s_date),
                    rollback      = s_rollback,
                    status        = s_status,
                    downtime_mins = int(s_downtime),
                    notes         = s_notes.strip() or None,
                )
                st.success("Deployment logged!")
                st.rerun()
            else:
                st.error("Service Name is required.")

    st.divider()
    st.header("📂 Add Document")
    with st.form("add_doc_form", clear_on_submit=True):
        title   = st.text_input("Title")
        content = st.text_area("Content", height=80)
        if st.form_submit_button("➕ Add"):
            if title.strip() and content.strip():
                add_document(title.strip(), content.strip())
                st.success("Added!")
            else:
                st.error("Both fields required.")

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab_dash, tab_dep, tab_docs, tab_ai = st.tabs([
    "🏠 Dashboard", "📋 Deployments", "📄 Documents", "💬 Ask AI"
])

# ── Tab 1: Dashboard ─────────────────────────────────────────────────────────
with tab_dash:
    deps = get_all_deployments()

    total      = len(deps)
    success    = sum(1 for d in deps if str(d.get("status","")).strip().lower() == "success")
    failed     = total - success
    rollbacks  = sum(1 for d in deps if str(d.get("rollback","")).strip().lower() == "yes")
    total_down = sum(d.get("downtime_mins") or 0 for d in deps)
    rate       = round((success / total * 100), 1) if total else 0

    # ── Standard KPIs ────────────────────────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("🚀 Total Deployments", total)
    c2.metric("✅ Successful",         success)
    c3.metric("❌ Failed",             failed)
    c4.metric("🔁 Rollbacks",          rollbacks)
    c5.metric("📈 Success Rate",       f"{rate}%")

    st.divider()

    # ── DORA Metrics ─────────────────────────────────────────────────────────
    # DORA = DevOps Research & Assessment (Google) — industry benchmark metrics
    st.markdown("### 📐 DORA Metrics")
    st.caption("Industry-standard DevOps performance indicators (Google DORA research)")

    if deps:
        import math
        from datetime import datetime

        # 1. Deployment Frequency — deployments per day over the date range
        dates = []
        for d in deps:
            try:
                dates.append(datetime.strptime(str(d.get("deploy_date","")).split()[0], "%Y-%m-%d"))
            except ValueError:
                pass
        if len(dates) >= 2:
            date_range_days = max((max(dates) - min(dates)).days, 1)
            dep_freq = round(total / date_range_days, 2)
            if dep_freq >= 1:
                freq_label = f"{dep_freq:.1f}/day"
                freq_level = "Elite"
            elif dep_freq >= 1/7:
                freq_label = f"{round(dep_freq*7,1)}/week"
                freq_level = "High"
            else:
                freq_label = f"{round(dep_freq*30,1)}/month"
                freq_level = "Medium"
        else:
            freq_label = "N/A"
            freq_level = "—"

        # 2. Change Failure Rate (CFR) — % of deployments that caused failures
        cfr = round((failed / total * 100), 1) if total else 0
        cfr_level = "Elite" if cfr <= 5 else "High" if cfr <= 10 else "Medium" if cfr <= 15 else "Low"

        # 3. Mean Time To Recovery (MTTR) — avg downtime of failed deployments
        failed_downtimes = [d.get("downtime_mins") or 0 for d in deps
                            if str(d.get("status","")).lower() == "failed"]
        mttr = round(sum(failed_downtimes) / len(failed_downtimes), 1) if failed_downtimes else 0
        mttr_level = "Elite" if mttr <= 60 else "High" if mttr <= 24*60 else "Medium"

        # 4. Total downtime
        td_level = "Elite" if total_down == 0 else "High" if total_down < 30 else "Medium"

        d1, d2, d3, d4 = st.columns(4)
        d1.metric("⚡ Deployment Frequency", freq_label,
                  help="How often code is deployed to production. Elite = multiple/day")
        d1.caption(f"Level: **{freq_level}**")

        d2.metric("🔥 Change Failure Rate", f"{cfr}%",
                  help="% of deployments causing failures. Elite = 0–5%")
        d2.caption(f"Level: **{cfr_level}**")

        d3.metric("🛠️ MTTR", f"{mttr} mins",
                  help="Mean Time To Recovery — avg downtime of failed deploys. Elite = < 1hr")
        d3.caption(f"Level: **{mttr_level}**")

        d4.metric("⏱️ Total Downtime", f"{total_down} mins",
                  help="Cumulative downtime across all deployments")
        d4.caption(f"Level: **{td_level}**")
    else:
        st.info("Import deployment data to see DORA metrics.")

    st.divider()

    if not deps:
        st.info("No deployments yet. Log one via the sidebar or import an Excel file in the Deployments tab.")
    else:
        df_all = pd.DataFrame(deps)

        col_a, col_b = st.columns(2)

        with col_a:
            st.markdown("#### Deployments by Environment")
            env_counts = df_all["environment"].value_counts().reset_index()
            env_counts.columns = ["Environment", "Count"]
            st.bar_chart(env_counts.set_index("Environment"))

        with col_b:
            st.markdown("#### Total Downtime by Service (mins)")
            dt_data = df_all.groupby("service_name")["downtime_mins"].sum().reset_index()
            dt_data.columns = ["Service", "Downtime (mins)"]
            dt_data = dt_data[dt_data["Downtime (mins)"] > 0]
            if dt_data.empty:
                st.success("Zero downtime across all services!")
            else:
                st.bar_chart(dt_data.set_index("Service"))

        st.divider()
        st.markdown("#### Recent Deployments")
        for d in reversed(deps[-10:]):
            status_cls = "badge-success" if str(d.get("status","")).lower() == "success" else "badge-failed"
            env = str(d.get("environment","")).lower()
            env_cls = "badge-prod" if "prod" in env else "badge-stag" if "stag" in env else "badge-dev"
            st.markdown(
                f"**{d['service_name']}** `{d.get('version','')}` &nbsp;"
                f"<span class='{status_cls}'>{d.get('status','')}</span> &nbsp;"
                f"<span class='{env_cls}'>{d.get('environment','')}</span>",
                unsafe_allow_html=True,
            )
            st.caption(
                f"👤 {d.get('deployed_by','—')}  |  📅 {d.get('deploy_date','—')}  |  "
                f"⏱ {d.get('downtime_mins',0)} mins downtime  |  "
                f"🔁 Rollback: {d.get('rollback','No')}  |  📝 {d.get('notes','—')}"
            )
            st.write("")

# ── Tab 2: Deployments Table ──────────────────────────────────────────────────
with tab_dep:
    st.subheader("📋 Deployment History")

    uploaded = st.file_uploader("Import from Excel (.xlsx)", type=["xlsx"])
    if uploaded:
        from import_excel import import_deployments_from_excel
        import tempfile, os as _os
        with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
            tmp.write(uploaded.read())
            tmp_path = tmp.name
        clear_existing = st.checkbox("Clear existing deployments before import", value=False)
        if st.button("⬆️ Import"):
            import_deployments_from_excel(tmp_path, clear=clear_existing)
            _os.unlink(tmp_path)
            st.success("Import complete!")
            st.rerun()

    deps = get_all_deployments()
    if not deps:
        st.info("No deployments yet.")
    else:
        df = pd.DataFrame(deps)

        col_s, col_e, col_st = st.columns([2, 1, 1])
        search   = col_s.text_input("🔍 Search", placeholder="Service, version, notes…")
        envs     = ["All"] + sorted(df["environment"].dropna().unique().tolist())
        env_sel  = col_e.selectbox("Environment", envs)
        statuses = ["All", "Success", "Failed"]
        stat_sel = col_st.selectbox("Status", statuses)

        if env_sel  != "All":
            df = df[df["environment"] == env_sel]
        if stat_sel != "All":
            df = df[df["status"].str.lower() == stat_sel.lower()]
        if search.strip():
            mask = df.apply(lambda row: search.lower() in row.astype(str).str.lower().str.cat(), axis=1)
            df = df[mask]

        display = df.drop(columns=["id"])
        display.columns = ["Service", "Version", "Environment", "Deployed By", "Deploy Date", "Rollback?", "Status", "Downtime (mins)", "Notes"]
        st.dataframe(display, use_container_width=True, hide_index=True)
        st.caption(f"{len(df)} record(s) shown")

        # CSV Export
        csv = display.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Export to CSV",
            data=csv,
            file_name="deployments_export.csv",
            mime="text/csv",
        )

        with st.expander("🗑️ Delete a deployment"):
            all_deps = get_all_deployments()
            options = {f"[{d['id']}] {d['service_name']} {d.get('version','')} — {d.get('deploy_date','')}": d["id"] for d in all_deps}
            if options:
                to_del = st.selectbox("Select", list(options.keys()))
                if st.button("Delete", type="primary"):
                    delete_deployment(options[to_del])
                    st.rerun()

# ── Tab 3: Documents ──────────────────────────────────────────────────────────
with tab_docs:
    docs = get_all_documents()
    if not docs:
        st.info("No documents yet. Use the sidebar to add runbooks, post-mortems, SLAs etc.")
    else:
        st.write(f"**{len(docs)} document(s)**")
        for doc in docs:
            with st.expander(f"[{doc['id']}] {doc['title']}"):
                st.write(doc["content"])
                if st.button("🗑️ Delete", key=f"del_{doc['id']}"):
                    delete_document(doc["id"])
                    st.rerun()

# ── Tab 4: Ask AI ─────────────────────────────────────────────────────────────
with tab_ai:
    GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")

    if not GITHUB_TOKEN:
        st.error("**GITHUB_TOKEN not set.** Create a `.env` file with:\n```\nGITHUB_TOKEN=ghp_...your-token...\n```")
    else:
        client = OpenAI(base_url="https://models.inference.ai.azure.com", api_key=GITHUB_TOKEN)

        st.caption(
            "💡 Try: *Which services failed in Production?*  ·  "
            "*Total downtime for API Gateway?*  ·  "
            "*How many rollbacks happened in January?*"
        )

        if "messages" not in st.session_state:
            st.session_state.messages = []

        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        question = st.chat_input("Ask anything about your deployments…")
        if question:
            st.session_state.messages.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)

            deps = get_all_deployments()
            docs = get_all_documents()

            if not deps and not docs:
                answer = "No data yet. Import the deployment Excel file first."
            else:
                parts = []
                if deps:
                    lines = ["Deployment Records:"]
                    for d in deps:
                        lines.append(
                            f"- {d['service_name']} {d.get('version','')} | Env: {d.get('environment','')} | "
                            f"By: {d.get('deployed_by','')} | Date: {d.get('deploy_date','')} | "
                            f"Status: {d.get('status','')} | Rollback: {d.get('rollback','No')} | "
                            f"Downtime: {d.get('downtime_mins',0)} mins | Notes: {d.get('notes','')}"
                        )
                    parts.append("\n".join(lines))
                if docs:
                    parts.append("\n\n---\n\n".join(f"[{d['title']}]\n{d['content']}" for d in docs))

                context = "\n\n---\n\n".join(parts)
                system_prompt = (
                    "You are a DevOps assistant. Answer using ONLY the deployment data below. "
                    "Be concise and specific. If the answer is not in the data, say so.\n\n"
                    f"=== DATA ===\n{context}\n=== END DATA ==="
                )
                with st.spinner("Thinking…"):
                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[
                            {"role": "system", "content": system_prompt},
                            *[{"role": m["role"], "content": m["content"]} for m in st.session_state.messages],
                        ],
                        temperature=0.2,
                    )
                answer = response.choices[0].message.content.strip()

            st.session_state.messages.append({"role": "assistant", "content": answer})
            with st.chat_message("assistant"):
                st.markdown(answer)

        if st.session_state.messages:
            if st.button("🗑️ Clear chat"):
                st.session_state.messages = []
                st.rerun()
