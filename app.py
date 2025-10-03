import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime

# ------------------ База данных ------------------
conn = sqlite3.connect("personal_answers.db")
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS answers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student TEXT,
    answer TEXT,
    timestamp TEXT
)
""")
conn.commit()

# ------------------ Интерфейс ------------------
st.title("📝 Тренажёр личных ответов")

student = st.text_input("Введите своё имя:")
answer = st.text_area("Ваш ответ:")

if st.button("Сохранить"):
    if student and answer:
        cur.execute("INSERT INTO answers (student, answer, timestamp) VALUES (?, ?, ?)",
                    (student, answer, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        st.success("✅ Ответ сохранён!")
    else:
        st.error("Пожалуйста, заполните все поля.")

# ------------------ Просмотр ответов ------------------
st.markdown("---")
if st.checkbox("📊 Показать все ответы"):
    df = pd.read_sql("SELECT * FROM answers", conn)
    st.dataframe(df)

conn.close()
