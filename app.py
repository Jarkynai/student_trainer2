import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime
import plotly.express as px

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
st.set_page_config(page_title="Тренажёр для студентов направления ИБ", layout="wide")
st.title("Интерактивный дашборд личных ответов студентов направления ИБ")

# ------------------ Ввод нового ответа ------------------
st.sidebar.header("Добавить новый ответ")
student = st.sidebar.text_input("Введите своё имя:")
category = st.sidebar.selectbox("Категория ответа:", ["НЛП", "Якорение", "Субмодальности", "Раппорт"])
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

# ------------------ Фильтры ------------------
st.sidebar.markdown("---")
st.sidebar.header("Фильтры")
student_filter = st.sidebar.text_input("Фильтр по имени студента:")
category_filter = st.sidebar.selectbox("Фильтр по категории:", ["Все","НЛП", "Якорение", "Субмодальности", "Раппорт"])

filtered_df = df.copy()
if student_filter:
    filtered_df = filtered_df[filtered_df['student'].str.contains(student_filter, case=False)]
if category_filter != "Все":
    filtered_df = filtered_df[filtered_df['category'] == category_filter]

# ------------------ Карточки прогресса ------------------
st.markdown("---")
st.subheader("Прогресс по категориям")
categories = ["НЛП", "Якорение", "Субмодальности", "Раппорт"]

cols = st.columns(len(categories))
for i, cat in enumerate(categories):
    count = filtered_df[filtered_df['category'] == cat].shape[0]
    with cols[i]:
        st.markdown(f"<div style='background-color:#FFD580; padding:20px; border-radius:10px; text-align:center;'>"
                    f"<h3>{cat}</h3>"
                    f"<p style='font-size:24px; font-weight:bold'>{count} ответов</p></div>", unsafe_allow_html=True)

# ------------------ Графический анализ ------------------
st.markdown("---")
st.subheader("📈 Графики")

if not filtered_df.empty:
    # Круговая диаграмма по категориям
    category_summary = filtered_df['category'].value_counts().reset_index()
    category_summary.columns = ['Категория', 'Количество ответов']
    fig1 = px.pie(category_summary, names='Категория', values='Количество ответов',
                  title="Распределение ответов по категориям", color_discrete_sequence=px.colors.qualitative.Pastel)
    st.plotly_chart(fig1, use_container_width=True)

    # Бар-график по студентам
    student_summary = filtered_df['student'].value_counts().reset_index()
    student_summary.columns = ['Студент', 'Количество ответов']
    fig2 = px.bar(student_summary, x='Студент', y='Количество ответов', text='Количество ответов',
                  title="Количество ответов по студентам", color='Студент',
                  color_discrete_sequence=px.colors.qualitative.Bold)
    st.plotly_chart(fig2, use_container_width=True)
else:
    st.info("Нет данных для графиков.")

# ------------------ Таблица ответов ------------------
st.markdown("---")
st.subheader("📋 Все ответы")
st.dataframe(filtered_df[['student', 'category', 'answer', 'timestamp']])

# ------------------ Экспорт ------------------
if st.button("Экспортировать ответы в Excel"):
    filtered_df.to_excel("answers_lms_export.xlsx", index=False)
    st.success("✅ Экспорт выполнен! Файл: answers_lms_export.xlsx")

conn.close()
