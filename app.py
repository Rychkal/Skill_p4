import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
from datetime import datetime

# =============================================================================
# Настройка страницы
# =============================================================================
st.set_page_config(
    page_title="WeatherInsight",
    page_icon="🌦️",
    layout="wide"
)
st.title("🌦️ WeatherInsight: Анализ погодных данных")

# =============================================================================
# Загрузка данных из weather.db
# =============================================================================
DB_PATH = "data/weather.db"  # путь к базе данных относительно app.py

@st.cache_data
def load_data():
    try:
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query("SELECT * FROM weather ORDER BY date", conn)
        conn.close()
        df['date'] = pd.to_datetime(df['date'])
        return df
    except Exception as e:
        st.error(f"❌ Не удалось загрузить данные: {e}")
        return None

df = load_data()
if df is None:
    st.stop()

# =============================================================================
# Боковая панель: фильтры
# =============================================================================
st.sidebar.header("🔍 Фильтры")

# Выбор города
cities = sorted(df['city'].unique())
selected_city = st.sidebar.selectbox("Выберите город", cities)

# Выбор диапазона дат
min_date = df['date'].min().date()
max_date = df['date'].max().date()
date_range = st.sidebar.date_input(
    "Диапазон дат",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# =============================================================================
# Фильтрация данных
# =============================================================================
city_data = df[df['city'] == selected_city].copy()
if date_range and len(date_range) == 2:
    start_date, end_date = date_range
    city_data = city_data[
        (city_data['date'] >= pd.Timestamp(start_date)) &
        (city_data['date'] <= pd.Timestamp(end_date))
    ]

# =============================================================================
# Ключевые метрики
# =============================================================================
if not city_data.empty:
    rainy_days = city_data["is_rainy"].sum()
    avg_temp = city_data["avg_temp"].mean()
    # Проверяем наличие колонки comfort_index (факультативное задание)
    if "comfort_index" in city_data.columns:
        avg_comfort = city_data["comfort_index"].mean()
    else:
        avg_comfort = None

    col1, col2, col3 = st.columns(3)
    col1.metric("Средняя температура", f"{avg_temp:.1f}°C")
    col2.metric("Дождливых дней", int(rainy_days))
    if avg_comfort is not None:
        col3.metric("Средний комфорт", f"{avg_comfort:.1f}")
    else:
        col3.metric("Средний комфорт", "Н/Д")

    # =============================================================================
    # График температуры
    # =============================================================================
    st.subheader("📈 Средняя температура")
    fig_temp = px.line(
        city_data,
        x="date",
        y="avg_temp",
        title=f"Температура в {selected_city}",
        labels={"avg_temp": "Температура (°C)", "date": "Дата"}
    )
    st.plotly_chart(fig_temp, use_container_width=True)

    # =============================================================================
    # График индекса комфорта (факультативное задание)
    # =============================================================================
    if "comfort_index" in city_data.columns:
        st.subheader("🛋️ Индекс комфорта")
        fig_comfort = px.line(
            city_data,
            x="date",
            y="comfort_index",
            title=f"Комфортность погоды в {selected_city} (чем выше — тем комфортнее)",
            labels={"comfort_index": "Индекс комфорта", "date": "Дата"},
            color_discrete_sequence=["#1f77b4"]
        )
        st.plotly_chart(fig_comfort, use_container_width=True)

    # =============================================================================
    # Таблица последних данных
    # =============================================================================
    st.subheader("📋 Последние записи")
    st.dataframe(city_data.tail(10), use_container_width=True)

else:
    st.warning("Нет данных для выбранного фильтра.")