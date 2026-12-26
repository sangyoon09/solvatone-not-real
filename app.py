import streamlit as st
import pandas as pd
from datetime import time

st.title("카페인 잔류량 계산기")

# 유형별 (1시간 뒤 남는 비율 r, 취침 시 기준치 mg)
types = {
    "Type 1": (0.794, 50),
    "Type 2": (0.841, 40),
    "Type 3": (0.871, 30),
    "Type 4": (0.891, 25),
    "Type 5": (0.906, 15),
}
my_type = st.selectbox("내 유형", list(types), index=2)
r, limit = types[my_type]

st.header("마신 기록")
n = st.number_input("몇 번 마셨나요?", 1, 5, 2)
default_mg = [150, 20, 80, 80, 80]
default_t = [time(14, 0), time(18, 30), time(20, 0), time(21, 0), time(22, 0)]

records = []
for i in range(int(n)):
    c1, c2 = st.columns(2)
    mg = c1.number_input(f"{i+1}번 카페인(mg)", 0, 500, default_mg[i], key=f"mg{i}")
    t = c2.time_input(f"{i+1}번 마신 시각", default_t[i], key=f"t{i}")
    records.append((mg, t.hour + t.minute / 60))

st.header("시각")
now_t = st.time_input("지금 시각", time(20, 0))
bed_t = st.time_input("잘 시각", time(1, 0))
now = now_t.hour + now_t.minute / 60
bed = bed_t.hour + bed_t.minute / 60
if bed < now:          # 자정을 넘기면 24시간 더하기
    bed += 24

# 남은 양 = 마신 양 × r^(지난 시간), 기록마다 계산해서 더하기
def remaining(at):
    total = 0
    for mg, drink in records:
        hours = at - drink
        if hours >= 0:
            total += mg * r ** hours
    return total

now_left = remaining(now)
bed_left = remaining(bed)

st.header("결과")
st.metric("지금 남은 양", f"{now_left:.0f} mg")
st.metric("잘 때 남을 양", f"{bed_left:.0f} mg")

if bed_left > limit:
    st.error(f"잘 때 기준치({limit} mg)를 넘어요. 오늘은 그만 마시는 게 좋아요.")
else:
    more = (limit - bed_left) / r ** (bed - now)
    st.success(f"지금 약 {more:.0f} mg까지는 더 마셔도 기준치 안이에요.")

# 시간대별 그래프
start = min(d for _, d in records)
hours = [start + k * 0.5 for k in range(int((bed - start) * 2) + 1)]
df = pd.DataFrame(
    {"남은 양(mg)": [remaining(h) for h in hours], "기준치(mg)": [limit] * len(hours)},
    index=[h % 24 for h in hours],
)
st.line_chart(df)