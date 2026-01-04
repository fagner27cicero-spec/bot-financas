from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import gspread
from datetime import datetime

# ===== CONFIGURAÇÕES =====
TOKEN = "8294301172:AAHwUuJe9NiQpDJYxmo0Rku1rNYTy6S0CpU"
PLANILHA_NOME = "Finanças Telegram"
ARQUIVO_JSON = "credenciais.json"

# ===== GOOGLE SHEETS =====
gc = gspread.service_account(filename=ARQUIVO_JSON)
planilha = gc.open(PLANILHA_NOME)
aba_entradas = planilha.worksheet("ENTRADAS")
aba_gastos = planilha.worksheet("GASTOS")

# ===== COMANDOS =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 Bot de Finanças\n\n"
        "/ganho descrição valor\n"
        "/gasto descrição valor categoria\n"
        "/resumo"
    )

async def ganho(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        descricao = context.args[0]
        valor = float(context.args[1])
        data = datetime.now().strftime("%d/%m/%Y")
        aba_entradas.append_row([data, descricao, valor])
        await update.message.reply_text(f"💰 Ganho registrado: R$ {valor:.2f}")
    except:
        await update.message.reply_text("Uso correto:\n/ganho Salário 2500")

async def gasto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        descricao = context.args[0]
        valor = float(context.args[1])
        categoria = context.args[2]
        data = datetime.now().strftime("%d/%m/%Y")
        aba_gastos.append_row([data, descricao, valor, categoria])
        await update.message.reply_text(f"💸 Gasto registrado: R$ {valor:.2f}")
    except:
        await update.message.reply_text(
            "Uso correto:\n/gasto Mercado 120 alimentacao"
        )

async def resumo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    entradas = aba_entradas.col_values(3)[1:]
    gastos = aba_gastos.col_values(3)[1:]

    total_entradas = sum(map(float, entradas)) if entradas else 0
    total_gastos = sum(map(float, gastos)) if gastos else 0
    saldo = total_entradas - total_gastos

    await update.message.reply_text(
        f"📊 Resumo\n\n"
        f"💰 Entradas: R$ {total_entradas:.2f}\n"
        f"💸 Gastos: R$ {total_gastos:.2f}\n"
        f"📉 Saldo: R$ {saldo:.2f}"
    )

# ===== INICIALIZAÇÃO =====
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("ganho", ganho))
app.add_handler(CommandHandler("gasto", gasto))
app.add_handler(CommandHandler("resumo", resumo))

app.run_polling()
