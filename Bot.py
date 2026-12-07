import os
from threading import Thread
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from crewai import Agent, Task, Crew, Process
from langchain_openai import ChatOpenAI

# خادم ويب مصغر لإبقاء البوت مستيقظاً على Render
app_web = Flask('')

@app_web.route('/')
def home():
    return "Bot is alive 24/7!"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app_web.run(host='0.0.0.0', port=port)

# إعداد مفاتيح الاتصال من متغيرات البيئة للأمان
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
llm = ChatOpenAI(model="gpt-4o-mini")

researcher = Agent(
    role='باحث ومحلل',
    goal='تحليل طلب المستخدم بدقة',
    backstory='خبير في جمع وتحليل المعلومات.',
    llm=llm
)

writer = Agent(
    role='كاتب محتوى',
    goal='صياغة الرد النهائي بوضوح',
    backstory='كاتب محترف باللغة العربية.',
    llm=llm
)

def run_agents(user_query: str) -> str:
    task1 = Task(description=f"حلل الموضوع: {user_query}", expected_output="تحليل شامل", agent=researcher)
    task2 = Task(description="اكتب رداً نهائياً منسقاً بالعربية.", expected_output="رد نهائي", agent=writer)
    crew = Crew(agents=[researcher, writer], tasks=[task1, task2], process=Process.sequential)
    return str(crew.kickoff())

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("البوت يعمل 24/7! أرسل طلبك.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("جاري المعالجة بواسطة الوكلاء...")
    response = run_agents(update.message.text)
    await update.message.reply_text(response)

if __name__ == '__main__':
    Thread(target=run_web).start()
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()
