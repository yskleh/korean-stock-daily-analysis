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
        st.caption('아래는 임의의 참고 지표이며 매집을 확정하거나 투자 판단을 보장하지 않습니다. 조회 기간 내 거래일 기준입니다.')
        recent = df.tail(20)
        prior = df.iloc[-40:-20]
        if len(recent) == 20:
          st.metric('최근 20거래일 종가 범위', f"{recent['종가'].min():,.0f} ~ {recent['종가'].max():,.0f}원")
          total = recent['거래량'].sum()
          up = recent.loc[recent['종가'] > recent['시가'], '거래량'].sum()
          st.metric('상승일 거래량 비중 (종가 > 시가)', f'{up / total * 100:.2f}%' if total > 0 else '계산 불가')
        else:
          st.info('최근 20거래일 지표: 데이터 부족')
        if len(recent) == 20 and len(prior) == 20 and prior['거래량'].mean() > 0:
          change = (recent['거래량'].mean() / prior['거래량'].mean() - 1) * 100
          st.metric('직전 20거래일 대비 평균 거래량 변화', f'{change:+.2f}%')
        else:
          st.info('평균 거래량 변화: 40거래일 미만이거나 직전 평균 거래량이 0입니다.')
        st.line_chart(df[['종가','5일 이동평균','20일 이동평균']])
        st.dataframe(df.sort_index(ascending=False))
        st.download_button('CSV 다운로드', df.to_csv().encode('utf-8-sig'), 'stock.csv', 'text/csv')
    except Exception as e:
      st.error(f'시세 조회에 실패했습니다: {e}')
