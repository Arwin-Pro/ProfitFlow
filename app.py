import streamlit as st
import pandas as pd
import calendar
import os
import random
from datetime import datetime

st.set_page_config(page_title="ProfitFlow", page_icon="📊", layout="wide")

DATA_FILE = "data/projects.csv"
HISTORY_FILE = "data/daily_history.csv"

os.makedirs("data", exist_ok=True)

if not os.path.exists(DATA_FILE):
    pd.DataFrame(columns=[
        "Project Name",
        "Month",
        "Year",
        "Monthly Quota",
        "Days in Month",
        "Daily Quota"
    ]).to_csv(DATA_FILE, index=False)

if not os.path.exists(HISTORY_FILE):
    pd.DataFrame(columns=[
        "Date",
        "Project Name",
        "Sales",
        "Expenses",
        "Profit"
    ]).to_csv(HISTORY_FILE, index=False)

months = {
    "January": 1,
    "February": 2,
    "March": 3,
    "April": 4,
    "May": 5,
    "June": 6,
    "July": 7,
    "August": 8,
    "September": 9,
    "October": 10,
    "November": 11,
    "December": 12
}


def peso(amount):
    return f"₱{float(amount):,.2f}"


def percent(value):
    return f"{float(value):,.2f}%"


def load_projects():
    return pd.read_csv(DATA_FILE)


def load_history():
    history = pd.read_csv(HISTORY_FILE)

    if len(history) > 0:
        history["Date"] = pd.to_datetime(history["Date"]).dt.date.astype(str)

    return history


def save_projects(projects):
    projects.to_csv(DATA_FILE, index=False)


def save_history(history):
    history.to_csv(HISTORY_FILE, index=False)


def format_money_columns(dataframe):
    df_copy = dataframe.copy()

    money_cols = [
        "Monthly Quota",
        "Daily Quota",
        "Sales",
        "Expenses",
        "Profit",
        "Amount"
    ]

    for col in money_cols:
        if col in df_copy.columns:
            df_copy[col] = df_copy[col].apply(
                lambda x: peso(x) if pd.notnull(x) else x
            )

    return df_copy


def ai_recommendation(sales, expenses, daily_quota):
    profit = sales - expenses
    expense_ratio = expenses / sales if sales > 0 else 0

    if sales >= daily_quota and profit > 0:
        return random.choice([
            "🔥 Great work! You hit today's quota.",
            "🚀 Strong performance today.",
            "💰 Quota achieved! Keep going!"
        ])

    if sales < daily_quota:
        shortage = daily_quota - sales
        return f"⚠️ You missed today's quota by {peso(shortage)}."

    if expense_ratio > 0.60:
        return "📉 Expenses are too high compared to sales."

    if profit <= 0:
        return "💭 Profit is low or negative today."

    return "✨ Small improvements every day create long-term success."


def business_risk(projected_sales, monthly_quota, projected_profit, expense_ratio):
    if projected_sales >= monthly_quota and expense_ratio <= 60 and projected_profit > 0:
        return "LOW"

    if projected_sales >= monthly_quota * 0.80 and projected_profit > 0:
        return "MODERATE"

    return "HIGH"


def health_score(projected_sales, monthly_quota, projected_profit, expense_ratio):
    if monthly_quota <= 0:
        return 0

    quota_score = min(projected_sales / monthly_quota, 1) * 45
    profit_score = 35 if projected_profit > 0 else 0
    expense_score = max(0, 20 - max(0, expense_ratio - 40))

    return min(round(quota_score + profit_score + expense_score), 100)


with st.sidebar:
    st.header("ProfitFlow")

    st.subheader("💎 Premium")
    premium_user = st.checkbox("Activate Premium / Free Trial")

    if premium_user:
        st.success("💎 Premium Trial Active")
    else:
        st.info("🆓 Free Version Active")

    with st.expander("💎 Premium Includes"):
        st.write("📊 Executive Dashboard")
        st.write("🧾 Income Statement")
        st.write("📅 Weekly Reports")
        st.write("🔮 Forecasting")
        st.write("🚨 Risk Detection")
        st.write("🤖 AI CEO Insights")
        st.write("🏆 Achievements")
        st.write("📥 CSV Downloads")


st.title("ProfitFlow")
st.caption("Track. Analyze. Grow.")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "➕ Add Project",
    "📝 Daily Entry",
    "📊 Dashboard",
    "📜 History",
    "🗑️ Manage Projects"
])

df = load_projects()
history_df = load_history()
df = df.drop_duplicates(
    subset=["Project Name"],
    keep="last"
).reset_index(drop=True)

save_projects(df)


# =========================
# ADD PROJECT
# =========================

with tab1:
    st.subheader("Add New Quota Project")

    project_name = st.text_input(
        "Project Name",
        placeholder="Example: May 2026 Project"
    )

    selected_month = st.selectbox(
        "Select Month",
        list(months.keys())
    )

    year = st.number_input(
        "Year",
        min_value=2025,
        value=2026
    )

    monthly_quota = st.number_input(
        "Monthly Sales Target",
        min_value=0.0
    )

    if monthly_quota > 0:
        st.info(f"Monthly Target Preview: {peso(monthly_quota)}")

    if st.button("Save Project"):
        clean_project_name = project_name.strip()

        existing_names = df["Project Name"].astype(str).str.lower().tolist()

        if clean_project_name == "":
            st.error("Please enter a project name.")

        elif clean_project_name.lower() in existing_names:
            st.error("Project name already exists. Please use a different name.")

        elif monthly_quota <= 0:
            st.error("Please enter valid quota.")

        else:
            month_number = months[selected_month]
            days_in_month = calendar.monthrange(year, month_number)[1]
            daily_quota = monthly_quota / days_in_month

            new_project = pd.DataFrame([{
                "Project Name": clean_project_name,
                "Month": selected_month,
                "Year": year,
                "Monthly Quota": monthly_quota,
                "Days in Month": days_in_month,
                "Daily Quota": daily_quota
            }])

            updated_df = pd.concat([df, new_project], ignore_index=True)
            save_projects(updated_df)

            st.success("✅ Project saved successfully!")
            st.rerun()

    st.subheader("Saved Projects")
    st.dataframe(format_money_columns(df), use_container_width=True)


# =========================
# DAILY ENTRY
# =========================

with tab2:
    st.subheader("Daily Sales Checker")

    if len(df) > 0:
        selected_project = st.selectbox(
            "Choose Project",
            df["Project Name"].tolist(),
            key="entry_project"
        )

        project = df[df["Project Name"] == selected_project].iloc[0]
        daily_quota = project["Daily Quota"]

        st.info(f"🎯 Daily Quota: {peso(daily_quota)}")

        record_date = st.date_input("Record Date")
        record_date_str = str(record_date)

        today_sales = st.number_input(
            "Today's Sales",
            min_value=0.0
        )

        today_expenses = st.number_input(
            "Today's Expenses",
            min_value=0.0
        )

        profit = today_sales - today_expenses

        c1, c2, c3 = st.columns(3)
        c1.metric("Sales", peso(today_sales))
        c2.metric("Expenses", peso(today_expenses))
        c3.metric("Profit", peso(profit))

        if today_sales >= daily_quota:
            st.success(f"🔥 Quota Hit! Excess Sales: {peso(today_sales - daily_quota)}")
        else:
            shortage = daily_quota - today_sales
            st.error(f"⚠️ Quota missed by {peso(shortage)}")

        same_record = history_df[
            (history_df["Project Name"] == selected_project)
            & (history_df["Date"] == record_date_str)
        ]

        if len(same_record) > 0:
            st.info("ℹ️ A record already exists for this project and date. Saving will update it.")

        if st.button("Save Daily Record"):
            old_history = load_history()

            duplicate_mask = (
                (old_history["Project Name"] == selected_project)
                & (old_history["Date"] == record_date_str)
            )

            if duplicate_mask.any():
                old_history.loc[duplicate_mask, "Sales"] = today_sales
                old_history.loc[duplicate_mask, "Expenses"] = today_expenses
                old_history.loc[duplicate_mask, "Profit"] = profit

                save_history(old_history)
                st.success("✅ Existing daily record updated successfully!")

            else:
                new_record = pd.DataFrame([{
                    "Date": record_date_str,
                    "Project Name": selected_project,
                    "Sales": today_sales,
                    "Expenses": today_expenses,
                    "Profit": profit
                }])

                updated_history = pd.concat(
                    [old_history, new_record],
                    ignore_index=True
                )

                save_history(updated_history)
                st.success("✅ Daily record saved successfully!")

            st.rerun()

        st.subheader("🤖 AI Recommendation")
        st.info(ai_recommendation(today_sales, today_expenses, daily_quota))

    else:
        st.warning("⚠️ Add a project first.")


# =========================
# DASHBOARD
# =========================

with tab3:
    st.subheader("📊 Dashboard")

    if len(df) > 0:
        selected_project_dashboard = st.selectbox(
            "Choose Project",
            df["Project Name"].tolist(),
            key="dashboard_project"
        )

        project = df[df["Project Name"] == selected_project_dashboard].iloc[0]

        project_history = history_df[
            history_df["Project Name"] == selected_project_dashboard
        ].copy()

        if len(project_history) > 0:
            project_history["Date"] = pd.to_datetime(project_history["Date"])
            project_history = project_history.sort_values("Date")

            daily_quota = project["Daily Quota"]
            monthly_quota_value = project["Monthly Quota"]
            days_in_month = int(project["Days in Month"])

            total_sales = project_history["Sales"].sum()
            total_expenses = project_history["Expenses"].sum()
            total_profit = project_history["Profit"].sum()

            average_daily_sales = project_history["Sales"].mean()
            average_daily_profit = project_history["Profit"].mean()

            today = datetime.today()
            remaining_days = max(1, int(days_in_month - today.day))

            projected_sales = total_sales + (average_daily_sales * remaining_days)
            projected_profit = total_profit + (average_daily_profit * remaining_days)

            profit_margin = (total_profit / total_sales * 100) if total_sales > 0 else 0
            expense_ratio = (total_expenses / total_sales * 100) if total_sales > 0 else 0

            quota_progress = min(total_sales / monthly_quota_value, 1) if monthly_quota_value > 0 else 0
            quota_percent = quota_progress * 100

            risk = business_risk(
                projected_sales,
                monthly_quota_value,
                projected_profit,
                expense_ratio
            )

            score = health_score(
                projected_sales,
                monthly_quota_value,
                projected_profit,
                expense_ratio
            )

            overview_tab, income_tab, weekly_tab, forecast_tab, ai_tab, download_tab = st.tabs([
                "📈 Overview",
                "🧾 Income Statement",
                "📅 Weekly Report",
                "🔮 Forecast & Risk",
                "🤖 AI CEO Insights",
                "📥 Downloads"
            ])

            with overview_tab:
                st.subheader("Executive Overview")

                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Total Sales", peso(total_sales))
                c2.metric("Total Expenses", peso(total_expenses))
                c3.metric("Total Profit", peso(total_profit))
                c4.metric("Health Score", f"{score}/100")

                c5, c6, c7, c8 = st.columns(4)
                c5.metric("Profit Margin", percent(profit_margin))
                c6.metric("Expense Ratio", percent(expense_ratio))
                c7.metric("Avg Daily Sales", peso(average_daily_sales))
                c8.metric("Risk Level", risk)

                st.subheader("🎯 Monthly Quota Progress")
                st.progress(quota_progress)

                st.write(
                    f"{percent(quota_percent)} completed — "
                    f"{peso(total_sales)} / {peso(monthly_quota_value)}"
                )

                st.subheader("📈 Sales, Expenses, and Profit Chart")

                chart_data = project_history.set_index("Date")[[
                    "Sales",
                    "Expenses",
                    "Profit"
                ]]

                st.line_chart(chart_data)

            with income_tab:
                if premium_user:
                    st.subheader("🧾 Income Statement")

                    income_statement = pd.DataFrame({
                        "Category": [
                            "Revenue",
                            "Expenses",
                            "Net Profit",
                            "Profit Margin",
                            "Expense Ratio"
                        ],
                        "Amount": [
                            peso(total_sales),
                            peso(total_expenses),
                            peso(total_profit),
                            percent(profit_margin),
                            percent(expense_ratio)
                        ]
                    })

                    st.dataframe(income_statement, use_container_width=True)

                else:
                    st.warning("🔒 Premium locked.")

            with weekly_tab:
                if premium_user:
                    st.subheader("📅 Weekly Report")

                    project_history["Week"] = project_history["Date"].dt.isocalendar().week

                    weekly_summary = (
                        project_history.groupby("Week")[[
                            "Sales",
                            "Expenses",
                            "Profit"
                        ]]
                        .sum()
                        .reset_index()
                    )

                    st.dataframe(
                        format_money_columns(weekly_summary),
                        use_container_width=True
                    )

                    st.bar_chart(
                        weekly_summary.set_index("Week")[[
                            "Sales",
                            "Expenses",
                            "Profit"
                        ]]
                    )

                else:
                    st.warning("🔒 Premium locked.")

            with forecast_tab:
                if premium_user:
                    st.subheader("🔮 Forecast & Risk")

                    f1, f2, f3 = st.columns(3)
                    f1.metric("Projected Monthly Sales", peso(projected_sales))
                    f2.metric("Projected Monthly Profit", peso(projected_profit))
                    f3.metric("Monthly Quota", peso(monthly_quota_value))

                    st.caption(
                        "Forecast is based on current total sales, average daily performance, and remaining days in the month."
                    )

                    if projected_sales >= monthly_quota_value:
                        st.success(
                            f"🔥 Projected sales may exceed quota by "
                            f"{peso(projected_sales - monthly_quota_value)}"
                        )
                    else:
                        st.warning(
                            f"⚠️ Projected sales may miss quota by "
                            f"{peso(monthly_quota_value - projected_sales)}"
                        )

                    if quota_progress < 0.10:
                        st.info("🔵 Gathering more sales data for accurate forecasting.")
                    elif risk == "LOW":
                        st.success("🟢 Business risk level: LOW")
                    elif risk == "MODERATE":
                        st.warning("🟡 Business risk level: MODERATE")
                    else:
                        st.warning("🟠 Current trend is below monthly quota target.")

                else:
                    st.warning("🔒 Premium locked.")

            with ai_tab:
                if premium_user:
                    st.subheader("🤖 AI CEO Insights")

                    best_day = project_history.loc[project_history["Sales"].idxmax()]
                    worst_day = project_history.loc[project_history["Sales"].idxmin()]

                    st.success(
                        f"🏆 Best Sales Day: {best_day['Date'].date()} "
                        f"with {peso(best_day['Sales'])}"
                    )

                    st.warning(
                        f"📉 Lowest Sales Day: {worst_day['Date'].date()} "
                        f"with {peso(worst_day['Sales'])}"
                    )

                    st.subheader("Business Health Analysis")

                    if quota_progress < 0.10:
                        st.info("📊 More sales data is needed for deeper business analysis.")
                    elif risk == "LOW":
                        st.success("🟢 Excellent Status: Current trend is projected to exceed quota.")
                    elif risk == "MODERATE":
                        st.warning(
                            "🟡 Moderate Status: Current trend is close to quota but still needs consistency."
                        )
                    else:
                        st.warning(
                            "🟠 Current trend is still below monthly quota target. "
                            "Keep improving daily sales consistency."
                        )

                    st.subheader("CEO Recommendation")

                    if average_daily_sales < daily_quota:
                        st.warning(
                            "📌 Focus on increasing daily sales through promos, bundles, or peak-hour selling."
                        )
                    elif expense_ratio > 50:
                        st.warning(
                            "📌 Sales are good, but expenses are heavy. Review supplies, labor, and unnecessary costs."
                        )
                    elif profit_margin > 50:
                        st.success(
                            "📌 Strong profit margin detected. Consider scaling, increasing inventory, or expanding marketing."
                        )
                    else:
                        st.info(
                            "📌 Keep tracking daily. More records will make insights smarter."
                        )

                    st.subheader("🏆 Achievements")

                    achievements = []

                    if total_sales >= 10000:
                        achievements.append("🏆 First ₱10,000 Sales")

                    if total_profit > 0:
                        achievements.append("💰 Currently Profitable")

                    if quota_percent >= 50:
                        achievements.append("📈 Halfway to Quota")

                    if quota_percent >= 100:
                        achievements.append("🔥 Quota Crusher")

                    if risk == "LOW":
                        achievements.append("🟢 Low Risk Business Trend")

                    if score >= 90:
                        achievements.append("👑 Elite Business Health")

                    if achievements:
                        for badge in achievements:
                            st.success(badge)
                    else:
                        st.info("No achievements yet.")

                else:
                    st.warning("🔒 Premium locked.")

            with download_tab:
                if premium_user:
                    st.subheader("📥 Downloads")

                    st.download_button(
                        label="Download Daily History CSV",
                        data=project_history.to_csv(index=False),
                        file_name=f"{selected_project_dashboard}_history.csv",
                        mime="text/csv"
                    )

                else:
                    st.warning("🔒 Premium locked.")

        else:
            st.info("No records yet.")

    else:
        st.warning("⚠️ Add a project first.")


# =========================
# HISTORY
# =========================

with tab4:
    st.subheader("📜 Daily Sales History")

    if len(df) > 0:
        selected_project_history = st.selectbox(
            "Choose Project",
            df["Project Name"].tolist(),
            key="history_project"
        )

        project_history = history_df[
            history_df["Project Name"] == selected_project_history
        ].copy()

        if len(project_history) > 0:
            project_history["Date"] = pd.to_datetime(project_history["Date"])
            project_history = project_history.sort_values("Date")

            st.dataframe(
                format_money_columns(project_history),
                use_container_width=True
            )

        else:
            st.info("No records yet.")

    else:
        st.warning("⚠️ Add a project first.")


# =========================
# MANAGE PROJECTS
# =========================

with tab5:
    st.subheader("🗑️ Manage Projects")

    if len(df) > 0:
        st.dataframe(format_money_columns(df), use_container_width=True)

        st.divider()
        st.subheader("Edit Project")

        edit_project = st.selectbox(
            "Select Project to Edit",
            df["Project Name"].tolist(),
            key="edit_project"
        )

        selected_row = df[df["Project Name"] == edit_project].iloc[0]

        new_project_name = st.text_input(
            "New Project Name",
            value=selected_row["Project Name"]
        )

        new_month = st.selectbox(
            "New Month",
            list(months.keys()),
            index=list(months.keys()).index(selected_row["Month"])
        )

        new_year = st.number_input(
            "New Year",
            min_value=2025,
            value=int(selected_row["Year"])
        )

        new_monthly_quota = st.number_input(
            "New Monthly Quota",
            min_value=0.0,
            value=float(selected_row["Monthly Quota"])
        )

        if st.button("Update Project"):
            clean_new_name = new_project_name.strip()

            other_projects = df[df["Project Name"] != edit_project]
            other_names = other_projects["Project Name"].astype(str).str.lower().tolist()

            if clean_new_name == "":
                st.error("Project name cannot be empty.")

            elif clean_new_name.lower() in other_names:
                st.error("Another project already uses this name.")

            elif new_monthly_quota <= 0:
                st.error("Please enter a valid monthly quota.")

            else:
                month_number = months[new_month]
                new_days_in_month = calendar.monthrange(new_year, month_number)[1]
                new_daily_quota = new_monthly_quota / new_days_in_month

                df.loc[df["Project Name"] == edit_project, "Project Name"] = clean_new_name
                df.loc[df["Project Name"] == clean_new_name, "Month"] = new_month
                df.loc[df["Project Name"] == clean_new_name, "Year"] = new_year
                df.loc[df["Project Name"] == clean_new_name, "Monthly Quota"] = new_monthly_quota
                df.loc[df["Project Name"] == clean_new_name, "Days in Month"] = new_days_in_month
                df.loc[df["Project Name"] == clean_new_name, "Daily Quota"] = new_daily_quota

                history_df.loc[
                    history_df["Project Name"] == edit_project,
                    "Project Name"
                ] = clean_new_name

                save_projects(df)
                save_history(history_df)

                st.success("✅ Project updated successfully!")
                st.rerun()

        st.divider()
        st.subheader("Delete Project")

        delete_project = st.selectbox(
            "Select Project to Delete",
            df["Project Name"].tolist(),
            key="delete_project"
        )

        confirm_delete = st.checkbox(
            "I understand this will permanently delete the project and all records."
        )

        if st.button("Delete Project"):
            if confirm_delete:
                updated_projects = df[df["Project Name"] != delete_project]
                save_projects(updated_projects)

                updated_history = history_df[
                    history_df["Project Name"] != delete_project
                ]

                save_history(updated_history)

                st.success(f"✅ Project '{delete_project}' deleted.")
                st.rerun()

            else:
                st.warning("⚠️ Please confirm deletion.")

    else:
        st.info("No projects yet.")