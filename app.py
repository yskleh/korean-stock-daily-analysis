import re; from datetime import date, timedelta; import streamlit as st; from pykrx import stock
st.title('국내 주식 일별 분석')
st.caption('한국거래소 일별 시세 · 투자 판단의 참고용이며 실시간 시세가 아닙니다.')
ticker = st.text_input('종목코드 (6자리)', max_chars=6)
start = st.date_input('시작일', value=date.today()-timedelta(days=365))
end = st.date_input('종료일', value=date.today())
if st.button('조회'):
  if not re.fullmatch(r'\d{6}', ticker):
    st.error('6자리 숫자 종목코드를 입력하세요.')
  elif start > end:
    st.error('시작일은 종료일보다 늦을 수 없습니다.')
  else:
    try:
      df = stock.get_market_ohlcv_by_date(start.strftime('%Y%m%d'), end.strftime('%Y%m%d'), ticker)
      if df.empty:
        st.warning('해당 기간에 조회된 시세가 없습니다. 종목코드와 기간을 확인하세요.')
      else:
        df['등락률(%)'] = df['종가'].pct_change()*100
        df['5일 이동평균'] = df['종가'].rolling(5).mean()
        df['20일 이동평균'] = df['종가'].rolling(20).mean()
        st.subheader(f'{ticker} 일별 시세')
        st.line_chart(df[['종가','5일 이동평균','20일 이동평균']])
        st.dataframe(df.sort_index(ascending=False))
        st.download_button('CSV 다운로드', df.to_csv().encode('utf-8-sig'), 'stock.csv', 'text/csv')
    except Exception as e:
      st.error(f'시세 조회에 실패했습니다: {e}')
