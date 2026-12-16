import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


st.set_page_config(layout='wide', page_title='Startup Analysis')


df = pd.read_csv(r'C:\Users\Asus\Desktop\Startup-Funding-Analysis\startup_funding.csv')
df['Investors Name'] = df['Investors Name'].fillna('Undisclosed')
st.sidebar.title('StartUp Funding Analysis')
option = st.sidebar.selectbox('Select One',['Overall Analysis','StartUp','Investor'])

df.drop(columns=['Remarks'] , inplace=True)
df.set_index('Sr No' , inplace=True)

df.rename(columns={
    'Date dd/mm/yyyy': 'date',
    'Startup Name': 'startup',
    'Industry Vertical': 'vertical',
    'SubVertical': 'subvertical',
    'City  Location': 'city',
    'Investors Name': 'investors',
    'InvestmentnType': 'round',
    'Amount in USD': 'amount'
}, inplace=True)



df['amount'].fillna('0')
df['amount'] = df['amount'].str.replace(',','')
df['amount'] = df['amount'].str.replace('undisclosed','0')
df['amount'] = df['amount'].str.replace('unknown','0')
df['amount'] = df['amount'].str.replace('Undisclosed','0')
df = df[df['amount'].str.isdigit()]
df['amount'] = df['amount'].astype('float')


def to_inr(dollar):
    inr = dollar * 95.11
    return inr/10000000

df['amount'] = df['amount'].apply(to_inr)

df['date'] = pd.to_datetime(df['date'], errors='coerce')


df = df.dropna(subset=['date','startup','vertical','city','investors','round','amount'])

def load_investor_details(investor):
    st.title(investor)

    # recent 5 investments of the investor:

    last5_df = df[df['investors'].str.contains(investor, case=False, na=False)][['date','startup','vertical','city','round','amount']].head()

    st.subheader('Most Recent Investments')
    st.dataframe(last5_df)

    # biggest investments
    big_series = df[df['investors'].str.contains(investor, case=False, na=False)].groupby('startup')['amount'].sum().sort_values(ascending=False).head()

    st.subheader('Biggest Investments')
    st.dataframe(big_series)

    btn3 = st.button('Show Bar Graph')

    if btn3:
        fig, ax = plt.subplots()
        ax.bar(big_series.index, big_series.values)

        ax.set_xlabel('Startup')
        ax.set_ylabel('Amount (₹ Crores)')
        ax.set_title('Biggest Investments')

        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        st.pyplot(fig)


    # Sectorial wise investments:
    vertical_series = df[df['investors'].str.contains(investor, case=False, na=False)].groupby('vertical')['amount'].sum().sort_values(ascending=False)

    st.subheader('Invested Sectors')
    fig1 , ax1 = plt.subplots()
    ax1.pie(
        vertical_series.values,
        labels=vertical_series.index,
        autopct="%0.1f%%"
    )
    ax1.set_title('Sector-wise Investment Distribution')
    st.pyplot(fig1)

    # Rounds wise investments:

    round_series = df[df['investors'].str.contains(investor, case=False, na=False)].groupby('round')['amount'].sum().sort_values(ascending=False)
    
    st.subheader('Round Wise Distribution')
    fig2 , ax2 = plt.subplots()
    ax2.pie(
        round_series.values,
        labels=round_series.index,
        autopct="%0.1f%%"
    )
    ax2.set_title('Round Investment Distribution')
    st.pyplot(fig2)


    # City wise investment distribution:

    city_series = df[df['investors'].str.contains(investor, case=False, na=False)].groupby('city')['amount'].sum().sort_values(ascending=False)
        
    st.subheader('City Wise Distribution')
    fig3 , ax3 = plt.subplots()
    ax3.pie(
        city_series.values,
        labels=city_series.index,
        autopct="%0.1f%%"
    )
    ax3.set_title('City Investment Distribution')
    st.pyplot(fig3)

    # YoY Investments:

    df['year'] = df['date'].dt.year
    year_series = df[df['investors'].str.contains(investor, case=False, na=False)].groupby('year')['amount'].sum()

    st.subheader('City Wise Distribution')
    fig4 , ax4 = plt.subplots()
    ax4.plot(
        year_series.index,
        year_series.values,
        marker='o',
        linestyle='-',
        linewidth=2
    )

    ax4.set_xlabel('Year')
    ax4.set_ylabel('Total Investments')
    ax4.set_title('YoY Investments')
    st.pyplot(fig4)


def load_overall_analysis():
    st.title('Overall Analysis')

    # total invested amount:

    total_money = round(df['amount'].sum())
    st.metric('Total',str(total_money) + ' Cr')

    # maximum amount infused in a startup:

    max_money = df.groupby('startup')['amount'].max().sort_values(ascending=False).head(1).values[0]

    st.metric('Max',str(max_money) + ' Cr')

    # average ticket size:

    avg_money = df.groupby('startup')['amount'].sum().mean()

    st.metric('Avg',str(avg_money) + ' Cr')

    # total funded startups:

    total_startups = df['startup'].nunique()

    st.metric('Funded Startups',total_startups)


    df['month'] = df['date'].dt.month
    






if option == 'Overall Analysis':
    btn0 = st.sidebar.button('Show Overall Analysis')
    if btn0:
        load_overall_analysis()
elif option == 'StartUp':
    st.title('StartUp')
    st.sidebar.selectbox('Select StartUp',sorted(df['startup'].unique().tolist()))
    btn1 = st.sidebar.button('Find StartUp Details')
else:
    st.title('Investor')
    selected_investor = st.sidebar.selectbox('Select Investor',sorted(set(df['investors'].str.split(',').sum())))

    btn2 = st.sidebar.button('Find Investor Details')

    if btn2:
        st.session_state['show_investor'] = True
        st.session_state['selected_investor'] = selected_investor

    if st.session_state.get('show_investor', False):
        if st.session_state.get('selected_investor') == selected_investor:
            load_investor_details(selected_investor)







