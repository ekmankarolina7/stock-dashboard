import streamlit as st, pandas as pd, numpy as np, yfinance as yf
import plotly.express as px

st.title('Stock Dashboard')
ticker = st.sidebar.text_input('Ticker')
start_date = st.sidebar.date_input('Start Date')
end_date = st.sidebar.date_input('End Date')

data = yf.download(
    ticker, 
    start=start_date.strftime("%Y-%m-%d"), 
    end=end_date.strftime("%Y-%m-%d")
)

y_column = 'Adj Close' if 'Adj Close' in data.columns else 'Close'
fig = px.line(data, x=data.index, y=data[y_column].squeeze(), title=ticker)
st.plotly_chart(fig)

pricing_data, fundemental_data, news = st.tabs(["Pricing Data", "Fundemental Data", "Top 10 News"])
                                               
with pricing_data:
    st.header('Price Movements')
    data2 = data
    col = 'Adj Close' if 'Adj Close' in data.columns else 'Close'

    data2['% Change'] = data[col] / data[col].shift(1) - 1
    data2.dropna(inplace = True)
    st.write(data2)
    annual_return = data2['% Change'].mean()*252*100
    st.write('Annual Return is', annual_return, '%')
    stdev = np.std(data2['% Change']*np.sqrt(252))
    st.write('Standard Devision is', stdev*100, '%')
    st.write('Risk Adj. Return is', annual_return/(stdev*100))

from alpha_vantage.fundamentaldata import FundamentalData
import time
with fundemental_data:
    key = '17X5Q99HA54BXR1V'
    fd = FundamentalData(key, output_format = 'pandas')
    st.subheader('Balance Sheet')
    balance_sheet= fd.get_balance_sheet_annual(ticker)[0]
    st.write(balance_sheet)
    time.sleep(1)
    st.subheader('Income Statement')
    income_statement = fd.get_income_statement_annual(ticker)[0]
    st.write(income_statement)
    time.sleep(1)
    st.subheader('Cash Flow Statement')
    cash_flow = fd.get_cash_flow_annual(ticker)[0]
    st.write(cash_flow)

from stocknews import StockNews
with news:
    st.header(f'News of {ticker}')
    sn = StockNews(ticker, save_news=False)
    df_news = sn.read_rss()
    for i in range(10):
        st.subheader(f'News {i+1}')
        st.write(df_news['published'] [i])
        st.write(df_news['title'] [i])
        st.write(df_news['summary'] [i])
        title_sentiment = df_news['sentiment_title'][i]
        st.write(f'Title Sentiment {title_sentiment}')
        news_sentiment = df_news['sentiment_summary'][i]
        st.write(f'News Sentiment {news_sentiment}')
