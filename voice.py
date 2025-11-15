import streamlit as st
import sounddevice as sd
import numpy as np
import wavio
from openai import OpenAI
import os

# 🔑 تنظیم کلید API
import os
os.environ["OPENAI_API_KEY"] = "aa-qfTFAs13jgf9PWbibrn47lYNXGLeGvey2PDZ1CFaDboqtiyB"
os.environ["OPENAI_BASE_URL"] = "https://api.avalapis.ir/v1"

client = OpenAI()

# ---------------------------
# تابع ارسال پیام به مدل
# ---------------------------
def ask_model(prompt):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content


# ---------------------------
# رابط Streamlit
# ---------------------------
st.title("🎤 چت‌بات پزشکی با ورودی صوتی")

# انتخاب نقش
role = st.selectbox("نقش خود را انتخاب کنید:", ["-- انتخاب کنید --", "بیمار", "پزشک"])

st.markdown("---")

# حافظه ساده برای ذخیره علائم
if "patient_symptoms" not in st.session_state:
    st.session_state.patient_symptoms = None


# ---------------------------
# اگر کاربر = بیمار
# ---------------------------
if role == "بیمار":

    st.subheader("🎙 ثبت علائم (صوتی)")

    duration = st.slider("مدت ضبط صدا (ثانیه):", 3, 15, 5)

    if st.button("🎤 شروع ضبط"):
        fs = 44100
        st.info("در حال ضبط...")
        audio = sd.rec(int(duration * fs), samplerate=fs, channels=1)
        sd.wait()
        st.success("ضبط تمام شد!")
        
        wavio.write("user_voice.wav", audio, fs, sampwidth=2)
        st.audio("user_voice.wav")

        # تبدیل صوت به متن
        try:
            with open("user_voice.wav", "rb") as f:
                transcript = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=f
                )
            text = transcript.text
            st.session_state.patient_symptoms = text
            st.success(f"📝 علائم استخراج شده: {text}")

            # تحلیل بیماری
            prompt = f"""
            تو یک پزشک اورژانس هستی.
            این علائم توسط بیمار گزارش شده است: {text}

            سه چیز را ارائه کن:
            1. شدت وضعیت (خفیف / متوسط / شدید)
            2. آیا نیاز فوری به مراجعه پزشک دارد؟
            3. محتمل‌ترین بیماری‌ها بر اساس علائم
            """

            answer = ask_model(prompt)
            st.info(answer)

        except Exception as e:
            st.error(f"خطا در پردازش صوت: {e}")


# ---------------------------
# اگر کاربر = پزشک
# ---------------------------
elif role == "پزشک":

    st.subheader("🔍 تحلیل پزشکی")

    if st.session_state.patient_symptoms is None:
        st.warning("‼ ابتدا بیمار باید علائم خود را ثبت کند.")
    else:
        st.success(f"علائم ثبت شده بیمار:\n{st.session_state.patient_symptoms}")

        if st.button("پیشنهاد سوالات تکمیلی"):
            prompt = f"""
            تو یک پزشک متخصص هستی.
            علائم بیمار این‌ها بوده است:
            {st.session_state.patient_symptoms}

            5 سؤال تکمیلی مهم برای تشخیص دقیق‌تر پیشنهاد کن.
            """

            answer = ask_model(prompt)
            st.info(answer)






