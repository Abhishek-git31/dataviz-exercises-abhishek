# Diagnose: "How do discounts affect profit?"
# next step down in the squiggle: from sub-categories to single order lines
# for now only the KPI band, the charts come in week 12
import streamlit as st
from utils import load_data

df = load_data()
period = f"{df['order_year'].min()}–{df['order_year'].max()}"

# split the order lines into discounted and full price
disc = df[df['discount'] > 0]
full = df[df['discount'] == 0]

disc_share = disc['sales'].sum() / df['sales'].sum()
disc_margin = disc['profit'].sum() / disc['sales'].sum()
full_margin = full['profit'].sum() / full['sales'].sum()
gap = (disc_margin - full_margin) * 100          # in percentage points
loss_lines = (df['profit'] < 0).sum()

st.title('How do discounts affect profit?')
st.caption(f'All Superstore order lines, {period}. A line counts as discounted when discount > 0.')

c1, c2, c3 = st.columns(3)
c1.metric('Sales sold at a discount', f'{disc_share:.1%}',
          border=True, height='stretch')
# the delta string starts with the sign so the arrow points the right way
c2.metric('Margin on discounted lines', f'{disc_margin:.1%}',
          f'{gap:+.1f} pts vs full price ({full_margin:.1%})',
          delta_color='blue' if gap >= 0 else 'orange',
          border=True, height='stretch')
c3.metric('Loss-making order lines', f'{loss_lines:,}',
          f'{loss_lines / len(df):.1%} of all {len(df):,} lines', delta_color='off',
          delta_arrow='off', border=True, height='stretch')
