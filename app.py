import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

# ------------------ Настройка базы данных ------------------
conn = sqlite3.connect("personal_answers.db", check_same_thread=False)
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS answers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student TEXT,
    category TEXT,
    answer TEXT,
    timestamp TEXT
)
""")
conn.commit()

# ------------------ Интерфейс Streamlit ------------------
st.set_page_config(page_title="🎓 LMS Премиум дашборд", layout="wide")
st.title("🌟 Премиум дашборд личных ответов студентов")

# ------------------ Ввод нового ответа ------------------
st.sidebar.header("Добавить новый ответ")
student = st.sidebar.text_input("Введите своё имя:")
category = st.sidebar.selectbox("Категория ответа:", ["Рефлексия", "Планы", "Оценка навыков", "Другое"])
answer = st.sidebar.text_area("Ваш ответ:")

if st.sidebar.button("Сохранить ответ"):
    if student and answer:
        cur.execute(
            "INSERT INTO answers (student, category, answer, timestamp) VALUES (?, ?, ?, ?)",
            (student, category, answer, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        st.sidebar.success("✅ Ответ сохранён!")
    else:
        st.sidebar.error("Пожалуйста, заполните все поля.")

# ------------------ Загрузка данных ------------------
df = pd.read_sql("SELECT * FROM answers", conn)
df['timestamp'] = pd.to_datetime(df['timestamp'])

# ------------------ Фильтры ------------------
st.sidebar.markdown("---")
st.sidebar.header("Фильтры")
student_filter = st.sidebar.text_input("Фильтр по имени студента:")
category_filter = st.sidebar.selectbox("Фильтр по категории:", ["Все", "Рефлексия", "Планы", "Оценка навыков", "Другое"])

filtered_df = df.copy()
if student_filter:
    filtered_df = filtered_df[filtered_df['student'].str.contains(student_filter, case=False)]
if category_filter != "Все":
    filtered_df = filtered_df[filtered_df['category'] == category_filter]

# ------------------ Премиум карточки прогресса ------------------
st.markdown("---")
st.subheader("📌 Прогресс по категориям")
categories = ["Рефлексия", "Планы", "Оценка навыков", "Другое"]
icons = ["📝", "📅", "📈", "💡"]
cols = st.columns(len(categories))
max_count = filtered_df.shape[0] if filtered_df.shape[0] > 0 else 1

for i, cat in enumerate(categories):
    count = filtered_df[filtered_df['category'] == cat].shape[0]
    progress = int((count / max_count) * 100)
    with cols[i]:
        st.markdown(f"""
        <div style='
            background: linear-gradient(135deg,#6CC1FF,#3A8DFF);
            padding:20px; border-radius:15px; text-align:center; color:white;'>
            <div style='font-size:32px'>{icons[i]}</div>
            <h3>{cat}</h3>
            <p style='font-size:24px; font-weight:bold'>{count} ответов</p>
            <progress value='{progress}' max='100' style='width:100%; height:20px;'></progress>
        </div>
        """, unsafe_allow_html=True)

# ------------------ Динамика по времени ------------------
st.markdown("---")
st.subheader("⏱ Динамика ответов студентов")

if not filtered_df.empty:
    # Группировка по дате
    filtered_df['date'] = filtered_df['timestamp'].dt.date
    daily_summary = filtered_df.groupby(['date', 'category']).size().reset_index(name='Количество ответов')

    # Линия прогресса по категориям с подсказками
    fig = px.line(daily_summary, x='date', y='Количество ответов', color='category',
                  markers=True, title="Динамика ответов по категориям",
                  hover_data={'date':True, 'category':True, 'Количество ответов':True})
    fig.update_traces(mode='lines+markers')
    st.plotly_chart(fig, use_container_width=True)

    # Активность студентов
    student_summary = filtered_df.groupby(['date','student']).size().reset_index(name='Количество ответов')
    fig2 = px.line(student_summary, x='date', y='Количество ответов', color='student',
                   markers=True, title="Динамика активности студентов",
                   hover_data={'date':True, 'student':True, 'Количество ответов':True})
    fig2.update_traces(mode='lines+markers')
    st.plotly_chart(fig2, use_container_width=True)
else:
    st.info("Нет данных для графиков.")

# ------------------ Таблица всех ответов ------------------
st.markdown("---")
st.subheader("📋 Все ответы")
st.dataframe(filtered_df[['student', 'category', 'answer', 'timestamp']])

# ------------------ Экспорт ------------------
if st.button("Экспортировать ответы в Excel"):
    filtered_df.to_excel("answers_premium_export.xlsx", index=False)
    st.success("✅ Экспорт выполнен! Файл: answers_premium_export.xlsx")

conn.close()
