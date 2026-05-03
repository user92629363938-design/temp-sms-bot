import requests
import re
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

TELEGRAM_BOT_TOKEN = "8718520154:AAGWqA7kXVs3GRZkkHVMEXe5iusOFi90_Xw"
TEMP_API_TOKEN = "2739|tnp_live_F7yX1YeKs16avc3MOsxYdES4CRdW0daA9hz2J8pfc8677b69"
DEFAULT_PHONE = "+14155550100"

BASE_URL = "https://api.temp-number.com/v1"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📱 *Temp SMS Bot'a hoş geldin!*\n\n"
        "Komutlar:\n"
        "• `/sms +numara` - SMS'leri getir\n"
        "• `/kod +numara` - Sadece kodu göster\n\n"
        "Örnek: `/sms +14155550100`",
        parse_mode='Markdown'
    )

async def get_sms(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ Numara gir!\nÖrnek: `/sms +14155550100`", parse_mode='Markdown')
        return
    
    phone = context.args[0]
    
    if not phone.startswith('+'):
        await update.message.reply_text("❌ Numara `+` ile başlamalı!", parse_mode='Markdown')
        return
    
    headers = {
        'Accept': 'application/json',
        'Authorization': f'Bearer {TEMP_API_TOKEN}'
    }
    
    try:
        await update.message.reply_text(f"🔍 *{phone}* kontrol ediliyor...", parse_mode='Markdown')
        
        response = requests.get(
            f"{BASE_URL}/receive-sms?phoneNumber={phone}",
            headers=headers,
            timeout=15
        )
        data = response.json()
        
        if data.get('success') and data['data'].get('messages'):
            messages = data['data']['messages']
            text = f"📩 *{phone}* - *{len(messages)}* SMS:\n\n"
            
            for msg in messages:
                kodlar = re.findall(r'\b\d{4,8}\b', msg['message'])
                kod_text = f"🔢 *Kod:* `{kodlar[0]}`\n" if kodlar else ""
                
                text += (
                    f"📤 *Kimden:* {msg['from']}\n"
                    f"💬 *Mesaj:* {msg['message']}\n"
                    f"{kod_text}"
                    f"🕐 *Tarih:* {msg['receivedAt']}\n"
                    f"{'─' * 25}\n"
                )
            
            await update.message.reply_text(text, parse_mode='Markdown')
        else:
            durum = data.get('data', {}).get('purchaseStatus', 'Bilinmiyor')
            await update.message.reply_text(
                f"📭 *{phone}* için SMS yok.\n"
                f"Durum: `{durum}`",
                parse_mode='Markdown'
            )
            
    except Exception as e:
        await update.message.reply_text(f"❌ Hata:\n`{str(e)}`", parse_mode='Markdown')

async def get_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ Numara gir!\nÖrnek: `/kod +14155550100`", parse_mode='Markdown')
        return
    
    phone = context.args[0]
    headers = {
        'Accept': 'application/json',
        'Authorization': f'Bearer {TEMP_API_TOKEN}'
    }
    
    try:
        response = requests.get(
            f"{BASE_URL}/receive-sms?phoneNumber={phone}",
            headers=headers,
            timeout=15
        )
        data = response.json()
        
        if data.get('success') and data['data'].get('messages'):
            son_msg = data['data']['messages'][0]
            kodlar = re.findall(r'\b\d{4,8}\b', son_msg['message'])
            
            if kodlar:
                await update.message.reply_text(
                    f"🔢 *Kod:*\n\n`{kodlar[0]}`\n\n"
                    f"📤 {son_msg['from']} | 🕐 {son_msg['receivedAt']}",
                    parse_mode='Markdown'
                )
            else:
                await update.message.reply_text(
                    f"❌ Kod bulunamadı.\nSon mesaj: `{son_msg['message']}`",
                    parse_mode='Markdown'
                )
        else:
            await update.message.reply_text("📭 Henüz SMS yok.")
            
    except Exception as e:
        await update.message.reply_text(f"❌ Hata: `{str(e)}`", parse_mode='Markdown')

def main():
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("sms", get_sms))
    app.add_handler(CommandHandler("kod", get_code))
    
    print("🤖 Bot çalışıyor...")
    app.run_polling()

if __name__ == "__main__":
    main()
