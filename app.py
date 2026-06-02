import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
import random
import importlib
import data_generator
importlib.reload(data_generator)
from data_generator import get_data, generate_new_orders

st.set_page_config(page_title="Merchandise Sales Analysis", page_icon="📊", layout="wide")

# Custom CSS
st.markdown("""
<style>
    .metric-value {
        font-size: 24px;
        font-weight: bold;
        color: #1f77b4;
    }
    .metric-label {
        font-size: 14px;
        color: #6c757d;
    }
</style>
""", unsafe_allow_html=True)

# Helper function for formatting
def format_currency(val):
    return f"${val:,.2f}"

def format_number(val):
    return f"{val:,.0f}"

def get_selection(event):
    if not event: return None
    selection = getattr(event, "selection", None)
    if selection is None and isinstance(event, dict):
        selection = event.get("selection", {})
    if selection is not None:
        points = getattr(selection, "points", [])
        if not points and isinstance(selection, dict):
            points = selection.get("points", [])
        if points and len(points) > 0:
            pt = points[0]
            val = None
            if isinstance(pt, dict) and "customdata" in pt:
                val = pt["customdata"]
            elif hasattr(pt, "customdata"):
                val = pt.customdata
            
            if val is not None:
                if isinstance(val, list):
                    return val
                elif isinstance(val, tuple):
                    return list(val)
                elif isinstance(val, dict):
                    return list(val.values())
                else:
                    return [val]
            
            if isinstance(pt, dict):
                if "x" in pt: return [pt["x"]]
                if "label" in pt: return [pt["label"]]
                if "y" in pt: return [pt["y"]]
            else:
                if hasattr(pt, "x"): return [pt.x]
                if hasattr(pt, "label"): return [pt.label]
                if hasattr(pt, "y"): return [pt.y]
    return None

def show_detail_panel(filtered_df, title="Selected Details"):
    if filtered_df.empty:
        st.warning("No data found for the current selection.")
        return
    st.markdown("---")
    st.markdown(f"### 🎯 {title}")
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    kpi1.metric("Total Revenue", format_currency(filtered_df['Total Sales'].sum()))
    kpi2.metric("Total Profit", format_currency(filtered_df['Net Profit'].sum()))
    kpi3.metric("Total Orders", format_number(len(filtered_df)))
    kpi4.metric("Avg Rating", f"{filtered_df['Rating'].mean():.2f} ⭐")
    st.dataframe(
        filtered_df.sort_values('Order Date', ascending=False),
        use_container_width=True,
        hide_index=True,
        column_order=["Order Date", "Order ID", "Product Category", "Product ID", "Total Sales", "Net Profit", "Qty", "City", "Country", "Rating", "Review Category"]
    )

if "df" not in st.session_state:
    st.session_state.df = get_data()

df = st.session_state.df

st.sidebar.title("Merchandise Sales")

real_time = st.sidebar.checkbox("Live Real-Time Updates", value=True)

if st.sidebar.button("🔄 Refresh Data", use_container_width=True):
    st.session_state.df = get_data()
    st.rerun()

st.sidebar.markdown("---")
page = st.sidebar.radio("Navigation", ["Overview", "Product Analysis", "Customer Analysis", "Month-wise Financial Breakdown"])

def render_overview_tab(df, metric_col, metric_label, format_func):
    df_key = f"recent_orders_{metric_col}"
    graph_df = df
    selected_product_id = None
    
    if df_key in st.session_state:
        state = st.session_state[df_key]
        rows = getattr(getattr(state, "selection", None), "rows", [])
        if not rows and isinstance(state, dict):
            rows = state.get("selection", {}).get("rows", [])
            
        if rows:
            recent_for_selection = df.sort_values('Order Date', ascending=False).head(10)
            if rows[0] < len(recent_for_selection):
                selected_product_id = recent_for_selection.iloc[rows[0]]['Product ID']
                graph_df = df[df['Product ID'] == selected_product_id]
                
    if selected_product_id:
        st.info(f"📊 Currently showing graph data filtered for Product ID: **{selected_product_id}** (Clear selection in the table below to view all products)")

    col1, col2 = st.columns([3, 1])
    with col1:
        st.subheader(f"{metric_label} OVER TIME")
        if metric_col == 'Order ID': # count
            time_df = graph_df.groupby(['Year', 'Month', 'Month Name'])[metric_col].count().reset_index()
        else:
            time_df = graph_df.groupby(['Year', 'Month', 'Month Name'])[metric_col].sum().reset_index()
        
        time_df['Date'] = pd.to_datetime(time_df['Year'].astype(str) + '-' + time_df['Month'].astype(str), format='%Y-%m')
        time_df = time_df.sort_values('Date')
        
        fig = px.line(time_df, x='Date', y=metric_col, markers=True)
        fig.update_traces(line_color='#1f77b4', marker=dict(size=8))
        fig.update_layout(xaxis_title="", yaxis_title=metric_label, margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader(f"{metric_label.upper()}")
        max_date = df['Order Date'].max()
        mtd_df = graph_df[(graph_df['Order Date'].dt.year == max_date.year) & (graph_df['Order Date'].dt.month == max_date.month)]
        
        if metric_col == 'Order ID':
            total_val = len(graph_df)
            mtd_val = len(mtd_df)
        else:
            total_val = graph_df[metric_col].sum()
            mtd_val = mtd_df[metric_col].sum()
            
        fig_mtd = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = (mtd_val / total_val) * 100 if total_val > 0 else 0,
            number = {'suffix': "%", 'valueformat': '.2f'},
            title = {'text': f"<span style='font-size:1.5em;color:blue'>{format_func(mtd_val)}</span><br><span style='font-size:0.8em;color:gray'>MTD</span>"},
            gauge = {
                'axis': {'range': [0, 100], 'visible': False},
                'bar': {'color': "#1f77b4"},
                'bgcolor': "#e9ecef"
            }
        ))
        fig_mtd.update_layout(height=200, margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(fig_mtd, use_container_width=True)
        st.write(f"**{format_func(total_val)}** Total {metric_label.lower()}")
        
    st.markdown("---")
    st.subheader("RECENT ORDERS")
    recent = df.sort_values('Order Date', ascending=False).head(10)
    cols = ["Order Date", "Order ID", "Product Category", "Product ID", "Qty", "Total Sales", "Net Profit", "Shipping Charges", "Expense"]
    
    event = st.dataframe(
        recent[cols], 
        use_container_width=True, 
        hide_index=True,
        on_select="rerun",
        selection_mode="single-row",
        key=f"recent_orders_{metric_col}"
    )
    
    if len(event.selection.rows) > 0:
        selected_idx = event.selection.rows[0]
        selected_order = recent.iloc[selected_idx]
        
        st.markdown("### 🔍 Selected Order Financials")
        f_col1, f_col2, f_col3, f_col4, f_col5, f_col6 = st.columns(6)
        f_col1.metric("REVENUE", format_currency(selected_order["Total Sales"]))
        f_col2.metric("NET PROFIT", format_currency(selected_order["Net Profit"]))
        f_col3.metric("SALES VOLUME", format_number(selected_order["Qty"]))
        f_col4.metric("ORDER ID", selected_order["Order ID"])
        f_col5.metric("SHIPPING", format_currency(selected_order["Shipping Charges"]))
        f_col6.metric("EXPENSES", format_currency(selected_order["Expense"]))
        
        st.markdown("#### 📦 Product & Customer Info")
        d_col1, d_col2, d_col3, d_col4 = st.columns(4)
        
        with d_col1:
            st.metric("Product ID", selected_order["Product ID"])
            st.metric("Category", selected_order["Product Category"])
            unit_price = selected_order["Total Sales"] / selected_order["Qty"] if selected_order["Qty"] > 0 else 0
            st.metric("Est. Unit Price", format_currency(unit_price))
            
        with d_col2:
            st.metric("Rating", f"{selected_order['Rating']} ⭐")
            st.metric("Review", selected_order["Review Category"])
            st.caption(f"_{selected_order['Review']}_")
            
        with d_col3:
            st.metric("Customer Age", selected_order["Age"])
            st.metric("Gender", selected_order["Gender"])
            st.metric("Buyer Category", selected_order["Buyer Category"])
            
        with d_col4:
            st.metric("Location", f"{selected_order['City']}, {selected_order['Country']}")
            st.metric("Shipping Type", selected_order["Shipping Type"])
            st.metric("Tax Paid", format_currency(selected_order["Tax"]))


def render_product_tab(df, metric_col, metric_label, format_func):
    col1, col2 = st.columns([2, 1])
    selected_filter = None
    filter_title = None
    
    with col1:
        st.subheader(f"PRODUCT WISE {metric_label}")
        if metric_col == 'Order ID':
            prod_df = df.groupby(['Product ID', 'Product Category'])[metric_col].count().reset_index()
        else:
            prod_df = df.groupby(['Product ID', 'Product Category'])[metric_col].sum().reset_index()
            
        prod_df = prod_df.sort_values(metric_col, ascending=False)
        fig_prod = px.bar(prod_df, x='Product ID', y=metric_col, color='Product Category', text_auto='.2s', custom_data=['Product ID'])
        fig_prod.update_layout(xaxis_title="", yaxis_title=metric_label, margin=dict(l=0, r=0, t=30, b=0))
        event_prod = st.plotly_chart(fig_prod, use_container_width=True, on_select="rerun", key=f"prod_bar_{metric_col}")
        sel = get_selection(event_prod)
        if sel:
            selected_filter = ('Product ID', sel[0])
            filter_title = f"Details for Product: {sel[0]}"
        
    with col2:
        st.subheader(f"SHIPPING WISE {metric_label} DISTRIBUTION")
        if metric_col == 'Order ID':
            country_df = df.groupby('Shipping Type')[metric_col].count().reset_index()
        else:
            country_df = df.groupby('Shipping Type')[metric_col].sum().reset_index()
            
        fig_country = px.pie(country_df, values=metric_col, names='Shipping Type', hole=0.6, custom_data=['Shipping Type'])
        fig_country.update_traces(textposition='outside', textinfo='percent+label')
        fig_country.update_layout(margin=dict(l=0, r=0, t=30, b=0))
        event_ship = st.plotly_chart(fig_country, use_container_width=True, on_select="rerun", key=f"prod_pie_{metric_col}")
        sel = get_selection(event_ship)
        if sel:
            selected_filter = ('Shipping Type', sel[0])
            filter_title = f"Details for Shipping Type: {sel[0]}"
        
    col3, col4 = st.columns([2, 1])
    with col3:
        st.subheader(f"{metric_label} BY CUSTOMER SENTIMENTS")
        if metric_col == 'Order ID':
            sent_df = df.groupby('Review Category')[metric_col].count().reset_index()
        else:
            sent_df = df.groupby('Review Category')[metric_col].sum().reset_index()
            
        sent_df['Dummy'] = metric_label
        fig_sent = px.bar(sent_df, y='Dummy', x=metric_col, color='Review Category', orientation='h', text_auto='.2s', custom_data=['Review Category'])
        fig_sent.update_layout(barmode='stack', yaxis_title="", xaxis_title=metric_label, showlegend=True, height=150, margin=dict(l=0, r=0, t=0, b=0))
        fig_sent.update_yaxes(visible=False)
        event_sent = st.plotly_chart(fig_sent, use_container_width=True, on_select="rerun", key=f"prod_sent_{metric_col}")
        sel = get_selection(event_sent)
        if sel:
            selected_filter = ('Review Category', sel[0])
            filter_title = f"Details for Sentiment: {sel[0]}"
        
    with col4:
        st.subheader(f"{metric_label} BY AVERAGE RATINGS")
        avg_rating = df['Rating'].mean()
        st.markdown(f"<h2 style='text-align: center'>{avg_rating:.2f} / 5.00</h2>", unsafe_allow_html=True)
        
        if metric_col == 'Order ID':
            rating_df = df.groupby('Rating')[metric_col].count().reset_index()
        else:
            rating_df = df.groupby('Rating')[metric_col].sum().reset_index()
            
        rating_df = rating_df.sort_values('Rating', ascending=False)
        fig_rat = px.bar(rating_df, y='Rating', x=metric_col, orientation='h', text_auto='.2s', custom_data=['Rating'])
        fig_rat.update_yaxes(type='category')
        fig_rat.update_layout(xaxis_title="", yaxis_title="Star Rating", margin=dict(l=0, r=0, t=0, b=0), height=250)
        event_rat = st.plotly_chart(fig_rat, use_container_width=True, on_select="rerun", key=f"prod_rat_{metric_col}")
        sel = get_selection(event_rat)
        if sel:
            selected_filter = ('Rating', sel[0])
            filter_title = f"Details for Rating: {sel[0]} Stars"

    if selected_filter:
        filtered_df = df[df[selected_filter[0]] == selected_filter[1]]
        show_detail_panel(filtered_df, filter_title)


def render_customer_tab(df, metric_col, metric_label):
    col1, col2, col3 = st.columns([1, 2, 1])
    selected_filter = None
    filter_title = None
    
    def agg(grp):
        return df.groupby(grp)[metric_col].nunique().reset_index() if metric_col == 'Order ID' else (df.groupby(grp)[metric_col].sum().reset_index() if metric_col != 'Order ID (count)' else df.groupby(grp)['Order ID'].count().reset_index())

    actual_col = 'Order ID' if metric_col == 'Order ID' or metric_col == 'Order ID (count)' else metric_col

    with col1:
        st.subheader(f"{metric_label} BY PRODUCT CATEGORY")
        cat_df = agg('Product Category')
        fig_cat = px.pie(cat_df, values=actual_col, names='Product Category', hole=0.6, custom_data=['Product Category'])
        fig_cat.update_layout(margin=dict(l=0, r=0, t=30, b=0))
        event_cat = st.plotly_chart(fig_cat, use_container_width=True, on_select="rerun", key=f"cust_cat_{metric_col}")
        sel = get_selection(event_cat)
        if sel:
            selected_filter = ('Product Category', sel[0])
            filter_title = f"Details for Category: {sel[0]}"
        
        st.subheader("CORRELATION (RATING VS SALES)")
        corr_df = df.groupby(['Rating', 'Review Category']).agg({'Order ID': 'nunique', 'Total Sales': 'sum', 'Qty': 'sum'}).reset_index()
        size_col = 'Order ID' if metric_col in ['Order ID', 'Order ID (count)'] else ('Qty' if metric_col == 'Qty' else 'Total Sales')
        fig_corr = px.scatter(corr_df, x='Rating', y='Total Sales', size=size_col, color='Review Category', custom_data=['Rating', 'Review Category'])
        fig_corr.update_layout(margin=dict(l=0, r=0, t=30, b=0), height=300)
        event_corr = st.plotly_chart(fig_corr, use_container_width=True, on_select="rerun", key=f"cust_corr_{metric_col}")
        sel = get_selection(event_corr)
        if sel:
            selected_filter = ('MULTI', sel)
            filter_title = f"Details for Rating {sel[0]} & Sentiment {sel[1]}"
            
    with col2:
        st.subheader(f"{metric_label} BY AGE GROUPS")
        age_df = agg(['Age Group', 'Gender'])
        fig_age = px.bar(age_df, x='Age Group', y=actual_col, color='Gender', barmode='group', text_auto='.2s', custom_data=['Age Group', 'Gender'])
        fig_age.update_layout(margin=dict(l=0, r=0, t=30, b=0))
        event_age = st.plotly_chart(fig_age, use_container_width=True, on_select="rerun", key=f"cust_age_{metric_col}")
        sel = get_selection(event_age)
        if sel:
            selected_filter = ('MULTI_AGE', sel)
            filter_title = f"Details for Age Group {sel[0]} & Gender {sel[1]}"
        
        st.subheader(f"{metric_label} BY BUYER'S CATEGORY")
        buyer_df = agg('Buyer Category').sort_values(actual_col, ascending=False)
        fig_buyer = px.bar(buyer_df, x='Buyer Category', y=actual_col, text_auto='.2s', color_discrete_sequence=['#1f77b4'], custom_data=['Buyer Category'])
        fig_buyer.update_layout(margin=dict(l=0, r=0, t=30, b=0), height=300)
        event_buyer = st.plotly_chart(fig_buyer, use_container_width=True, on_select="rerun", key=f"cust_buyer_{metric_col}")
        sel = get_selection(event_buyer)
        if sel:
            selected_filter = ('Buyer Category', sel[0])
            filter_title = f"Details for Buyer Category: {sel[0]}"
            
    with col3:
        st.subheader(f"{metric_label} BY SHIPPING TYPE")
        type_df = agg('Shipping Type')
        fig_type = px.pie(type_df, values=actual_col, names='Shipping Type', hole=0.6, custom_data=['Shipping Type'])
        fig_type.update_layout(margin=dict(l=0, r=0, t=30, b=0), height=250)
        event_type = st.plotly_chart(fig_type, use_container_width=True, on_select="rerun", key=f"cust_type_{metric_col}")
        sel = get_selection(event_type)
        if sel:
            selected_filter = ('Shipping Type', sel[0])
            filter_title = f"Details for Shipping Type: {sel[0]}"
        
        st.subheader(f"{metric_label} BY COUNTRY")
        country_df = agg('Country').sort_values(actual_col, ascending=True)
        fig_country = px.bar(country_df, y='Country', x=actual_col, orientation='h', text_auto='.2s', color_discrete_sequence=['#1f77b4'], custom_data=['Country'])
        fig_country.update_layout(margin=dict(l=0, r=0, t=30, b=0), height=350)
        event_country = st.plotly_chart(fig_country, use_container_width=True, on_select="rerun", key=f"cust_country_{metric_col}")
        sel = get_selection(event_country)
        if sel:
            selected_filter = ('Country', sel[0])
            filter_title = f"Details for Country: {sel[0]}"

    if selected_filter:
        if selected_filter[0] == 'MULTI':
            filtered_df = df[(df['Rating'] == selected_filter[1][0]) & (df['Review Category'] == selected_filter[1][1])]
        elif selected_filter[0] == 'MULTI_AGE':
            filtered_df = df[(df['Age Group'] == selected_filter[1][0]) & (df['Gender'] == selected_filter[1][1])]
        else:
            filtered_df = df[df[selected_filter[0]] == selected_filter[1]]
            
        show_detail_panel(filtered_df, filter_title)


if page == "Overview":
    st.header("Merchandise Sales Analysis / Overview")
    
    tabs = st.tabs(["REVENUE", "NET PROFIT", "SALES VOLUME", "ORDERS", "SHIPPING CHARGES", "EXPENSES"])
    
    with tabs[0]:
        render_overview_tab(df, 'Total Sales', 'REVENUE', format_currency)
    with tabs[1]:
        render_overview_tab(df, 'Net Profit', 'NET PROFIT', format_currency)
    with tabs[2]:
        render_overview_tab(df, 'Qty', 'SALES VOLUME', format_number)
    with tabs[3]:
        render_overview_tab(df, 'Order ID', 'ORDERS', format_number)
    with tabs[4]:
        render_overview_tab(df, 'Shipping Charges', 'SHIPPING CHARGES', format_currency)
    with tabs[5]:
        render_overview_tab(df, 'Expense', 'EXPENSES', format_currency)

elif page == "Product Analysis":
    st.header("Merchandise Sales Analysis / Product Analysis")
    tabs = st.tabs(["REVENUE", "NET PROFIT", "SALES VOLUME", "ORDERS", "SHIPPING CHARGES", "EXPENSES"])
    
    with tabs[0]:
        render_product_tab(df, 'Total Sales', 'REVENUE', format_currency)
    with tabs[1]:
        render_product_tab(df, 'Net Profit', 'NET PROFIT', format_currency)
    with tabs[2]:
        render_product_tab(df, 'Qty', 'SALES VOLUME', format_number)
    with tabs[3]:
        render_product_tab(df, 'Order ID', 'ORDERS', format_number)
    with tabs[4]:
        render_product_tab(df, 'Shipping Charges', 'SHIPPING CHARGES', format_currency)
    with tabs[5]:
        render_product_tab(df, 'Expense', 'EXPENSES', format_currency)

elif page == "Customer Analysis":
    st.header("Merchandise Sales Analysis / Customer Analysis")
    tabs = st.tabs(["SALES QUANTITY", "SALES REVENUE", "TOTAL CUSTOMERS"])
    
    with tabs[0]:
        render_customer_tab(df, 'Qty', 'SALES QUANTITY')
    with tabs[1]:
        render_customer_tab(df, 'Total Sales', 'SALES REVENUE')
    with tabs[2]:
        render_customer_tab(df, 'Order ID', 'TOTAL CUSTOMERS')

elif page == "Month-wise Financial Breakdown":
    st.header("Merchandise Sales Analysis / Month-wise Financial Breakdown")
    st.subheader("MONTH WISE FINANCIAL BREAKDOWN")
    
    pivot_df = df.groupby(['Year', 'Month', 'Month Name']).agg(
        Total_Orders=('Order ID', 'count'),
        Quantity_Sold=('Qty', 'sum'),
        Total_Tax=('Tax', 'sum'),
        Shipping_Chrgs=('Shipping Charges', 'sum'),
        Expense=('Expense', 'sum'),
        Revenue=('Total Sales', 'sum'),
        Net_Profit=('Net Profit', 'sum'),
        Avg_Rating=('Rating', 'mean')
    ).reset_index().sort_values(['Year', 'Month'])
    
    pivot_df['Orders (MOM)'] = pivot_df['Total_Orders'].pct_change() * 100
    pivot_df['Quantity (MOM)'] = pivot_df['Quantity_Sold'].pct_change() * 100
    pivot_df['Expense (MOM)'] = pivot_df['Expense'].pct_change() * 100
    pivot_df['Revenue (MOM)'] = pivot_df['Revenue'].pct_change() * 100
    pivot_df['Net Profit (MOM)'] = pivot_df['Net_Profit'].pct_change() * 100
    
    display_df = pivot_df.copy()
    
    def format_mom(val):
        if pd.isna(val): return ""
        if val > 0: return f"+{val:.1f}%"
        return f"{val:.1f}%"
        
    display_df['Orders (MOM)'] = display_df['Orders (MOM)'].apply(format_mom)
    display_df['Quantity (MOM)'] = display_df['Quantity (MOM)'].apply(format_mom)
    display_df['Expense (MOM)'] = display_df['Expense (MOM)'].apply(format_mom)
    display_df['Revenue (MOM)'] = display_df['Revenue (MOM)'].apply(format_mom)
    display_df['Net Profit (MOM)'] = display_df['Net Profit (MOM)'].apply(format_mom)
    
    display_df['Total_Tax'] = display_df['Total_Tax'].apply(format_currency)
    display_df['Shipping_Chrgs'] = display_df['Shipping_Chrgs'].apply(format_currency)
    display_df['Expense'] = display_df['Expense'].apply(format_currency)
    display_df['Revenue'] = display_df['Revenue'].apply(format_currency)
    display_df['Net_Profit'] = display_df['Net_Profit'].apply(format_currency)
    display_df['Avg_Rating'] = display_df['Avg_Rating'].apply(lambda x: f"{x:.2f}")
    
    display_df = display_df.drop(columns=['Month'])
    display_df = display_df.rename(columns={
        'Month Name': 'Month',
        'Total_Orders': 'Total Orders',
        'Quantity_Sold': 'Quantity Sold',
        'Total_Tax': 'Total Tax',
        'Shipping_Chrgs': 'Shipping Chrgs',
        'Net_Profit': 'Net Profit',
        'Avg_Rating': 'Avg Rating'
    })
    
    event_month = st.dataframe(
        display_df, 
        use_container_width=True, 
        hide_index=True,
        on_select="rerun",
        selection_mode="single-row",
        key="month_wise_df"
    )

    if len(event_month.selection.rows) > 0:
        selected_idx = event_month.selection.rows[0]
        selected_row = pivot_df.iloc[selected_idx]
        sel_year = selected_row['Year']
        sel_month = selected_row['Month']
        sel_month_name = selected_row['Month Name']
        
        st.markdown(f"### 📅 Details for {sel_month_name} {sel_year}")
        filtered_df = df[(df['Year'] == sel_year) & (df['Month'] == sel_month)]
        
        daily_df = filtered_df.groupby('Order Date').agg({'Total Sales': 'sum', 'Order ID': 'count'}).reset_index()
        
        d_col1, d_col2 = st.columns(2)
        selected_date = None
        
        with d_col1:
            fig_daily_sales = px.line(daily_df, x='Order Date', y='Total Sales', title='Daily Revenue Trend', markers=True, custom_data=['Order Date'])
            event_daily_sales = st.plotly_chart(fig_daily_sales, use_container_width=True, on_select="rerun", key="daily_sales")
            sel = get_selection(event_daily_sales)
            if sel: selected_date = sel[0]
                
        with d_col2:
            fig_daily_orders = px.line(daily_df, x='Order Date', y='Order ID', title='Daily Orders Trend', markers=True, custom_data=['Order Date'])
            event_daily_orders = st.plotly_chart(fig_daily_orders, use_container_width=True, on_select="rerun", key="daily_orders")
            sel = get_selection(event_daily_orders)
            if sel: selected_date = sel[0]
                
        if selected_date:
            try:
                selected_date_dt = pd.to_datetime(selected_date).strftime('%Y-%m-%d')
                daily_filtered = filtered_df[filtered_df['Order Date'].dt.strftime('%Y-%m-%d') == selected_date_dt]
                show_detail_panel(daily_filtered, f"Transactions on {selected_date_dt}")
            except:
                show_detail_panel(filtered_df, f"Transactions in {sel_month_name} {sel_year}")
        else:
            show_detail_panel(filtered_df, f"Transactions in {sel_month_name} {sel_year}")

if real_time:
    time.sleep(2)
    new_data = generate_new_orders(num_orders=random.randint(1, 3))
    st.session_state.df = pd.concat([st.session_state.df, new_data], ignore_index=True)
    st.rerun()
