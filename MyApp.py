
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Kenyan Microloan Dashboard", layout="wide")

@st.cache_data
def load_data():
    return pd.read_csv("microloan_data.csv")

df = load_data()

st.title("Kenyan Microloan Dashboard")
st.markdown("Interactive dashboard built for the **microloan_data.csv** dataset.")

# Sidebar
st.sidebar.header("Filter Panel")

county_options = sorted(df["County"].dropna().unique().tolist())
gender_options = sorted(df["Gender"].dropna().unique().tolist())
employment_options = sorted(df["Employment_Status"].dropna().unique().tolist())
purpose_options = sorted(df["Loan_Purpose"].dropna().unique().tolist())
default_options = sorted(df["Default_Status"].dropna().unique().tolist())

selected_counties = st.sidebar.multiselect("Select County", county_options, default=county_options)
selected_gender = st.sidebar.multiselect("Select Gender", gender_options, default=gender_options)
selected_employment = st.sidebar.multiselect("Select Employment Status", employment_options, default=employment_options)
selected_purpose = st.sidebar.multiselect("Select Loan Purpose", purpose_options, default=purpose_options)
selected_default = st.sidebar.multiselect("Select Default Status", default_options, default=default_options)

loan_range = st.sidebar.slider(
    "Loan Amount Range",
    min_value=int(df["Loan_Amount"].min()),
    max_value=int(df["Loan_Amount"].max()),
    value=(int(df["Loan_Amount"].min()), int(df["Loan_Amount"].max()))
)

income_range = st.sidebar.slider(
    "Monthly Income Range",
    min_value=int(df["Monthly_Income"].min()),
    max_value=int(df["Monthly_Income"].max()),
    value=(int(df["Monthly_Income"].min()), int(df["Monthly_Income"].max()))
)

age_range = st.sidebar.slider(
    "Age Range",
    min_value=int(df["Age"].min()),
    max_value=int(df["Age"].max()),
    value=(int(df["Age"].min()), int(df["Age"].max()))
)

filtered_df = df[
    (df["County"].isin(selected_counties)) &
    (df["Gender"].isin(selected_gender)) &
    (df["Employment_Status"].isin(selected_employment)) &
    (df["Loan_Purpose"].isin(selected_purpose)) &
    (df["Default_Status"].isin(selected_default)) &
    (df["Loan_Amount"].between(loan_range[0], loan_range[1])) &
    (df["Monthly_Income"].between(income_range[0], income_range[1])) &
    (df["Age"].between(age_range[0], age_range[1]))
].copy()

# KPIs
st.subheader("Key Metrics")
col1, col2, col3, col4, col5 = st.columns(5)

total_clients = len(filtered_df)
total_loans = filtered_df["Loan_Amount"].sum()
avg_income = filtered_df["Monthly_Income"].mean() if not filtered_df.empty else 0
avg_interest = filtered_df["Interest_Rate"].mean() if not filtered_df.empty else 0
default_rate = (
    (filtered_df["Default_Status"] == "Yes").mean() * 100
    if not filtered_df.empty else 0
)

col1.metric("Total Clients", f"{total_clients}")
col2.metric("Total Loan Amount", f"KES {total_loans:,.0f}")
col3.metric("Average Income", f"KES {avg_income:,.0f}")
col4.metric("Average Interest Rate", f"{avg_interest:.1f}%")
col5.metric("Default Rate", f"{default_rate:.1f}%")

st.markdown("---")

# Data preview
left, right = st.columns([2, 1])

with left:
    st.subheader("Filtered Dataset")
    st.dataframe(filtered_df, use_container_width=True)

with right:
    st.subheader("Download Filtered Data")
    csv = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download CSV",
        data=csv,
        file_name="filtered_microloan_data.csv",
        mime="text/csv"
    )

st.markdown("---")

# Charts row 1
st.subheader("Dashboard Visualizations")
chart1, chart2 = st.columns(2)

with chart1:
    st.markdown("**Loan Amount Distribution**")
    fig, ax = plt.subplots()
    ax.hist(filtered_df["Loan_Amount"].dropna(), bins=10)
    ax.set_xlabel("Loan Amount")
    ax.set_ylabel("Frequency")
    ax.set_title("Distribution of Loan Amount")
    st.pyplot(fig)

with chart2:
    st.markdown("**Monthly Income Distribution**")
    fig, ax = plt.subplots()
    ax.hist(filtered_df["Monthly_Income"].dropna(), bins=10)
    ax.set_xlabel("Monthly Income")
    ax.set_ylabel("Frequency")
    ax.set_title("Distribution of Monthly Income")
    st.pyplot(fig)

# Charts row 2
chart3, chart4 = st.columns(2)

with chart3:
    st.markdown("**Loans by County**")
    county_summary = filtered_df.groupby("County")["Loan_Amount"].sum().sort_values(ascending=False)
    st.bar_chart(county_summary)

with chart4:
    st.markdown("**Default Status Count**")
    default_summary = filtered_df["Default_Status"].value_counts()
    st.bar_chart(default_summary)

# Charts row 3
chart5, chart6 = st.columns(2)

with chart5:
    st.markdown("**Loan Purpose Count**")
    purpose_summary = filtered_df["Loan_Purpose"].value_counts()
    st.bar_chart(purpose_summary)

with chart6:
    st.markdown("**Employment Status Count**")
    employment_summary = filtered_df["Employment_Status"].value_counts()
    st.bar_chart(employment_summary)

# Scatter plot
st.markdown("### Income vs Loan Amount")
fig, ax = plt.subplots()
for status in filtered_df["Default_Status"].dropna().unique():
    subset = filtered_df[filtered_df["Default_Status"] == status]
    ax.scatter(subset["Monthly_Income"], subset["Loan_Amount"], label=status)
ax.set_xlabel("Monthly Income")
ax.set_ylabel("Loan Amount")
ax.set_title("Monthly Income vs Loan Amount")
ax.legend(title="Default Status")
st.pyplot(fig)

# Summary tables
st.markdown("### Summary Tables")
tab1, tab2 = st.tabs(["County Summary", "Employment Summary"])

with tab1:
    county_table = filtered_df.groupby("County").agg(
        Clients=("Customer_ID", "count"),
        Total_Loan=("Loan_Amount", "sum"),
        Avg_Income=("Monthly_Income", "mean"),
        Default_Count=("Default_Status", lambda x: (x == "Yes").sum())
    ).reset_index()
    st.dataframe(county_table, use_container_width=True)

with tab2:
    employment_table = filtered_df.groupby("Employment_Status").agg(
        Clients=("Customer_ID", "count"),
        Total_Loan=("Loan_Amount", "sum"),
        Avg_Interest=("Interest_Rate", "mean"),
        Default_Count=("Default_Status", lambda x: (x == "Yes").sum())
    ).reset_index()
    st.dataframe(employment_table, use_container_width=True)

# Insights
st.markdown("### Quick Insights")
if not filtered_df.empty:
    top_county = filtered_df.groupby("County")["Loan_Amount"].sum().idxmax()
    top_purpose = filtered_df["Loan_Purpose"].value_counts().idxmax()
    highest_default_group = (
        filtered_df.groupby("Employment_Status")["Default_Status"]
        .apply(lambda x: (x == "Yes").mean())
        .sort_values(ascending=False)
    )
    top_default_group = highest_default_group.idxmax()

    st.write(f"- The county with the highest total loan amount is **{top_county}**.")
    st.write(f"- The most common loan purpose is **{top_purpose}**.")
    st.write(f"- The employment group with the highest default share is **{top_default_group}**.")
else:
    st.warning("No data matches the selected filters. Please adjust the filter settings.")
