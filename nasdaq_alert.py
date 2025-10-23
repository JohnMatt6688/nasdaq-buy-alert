import yfinance as yf
import smtplib
from email.mime.text import MIMEText
from datetime import datetime
import os

# 配置参数（建议使用环境变量）
ETF_TICKER = "QQQ"          # 纳斯达克100 ETF
LOOKBACK_DAYS = 50          # 回看天数
THRESHOLD_PERCENT = 0.95    # 低于均线的 95% 视为低位

# 邮件配置（从环境变量读取）
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
TO_EMAIL = os.getenv("TO_EMAIL")

def get_low_signal():
    ticker = yf.Ticker(ETF_TICKER)
    hist = ticker.history(period=f"{LOOKBACK_DAYS+10}d")  # 多取几天以防周末
    if len(hist) < LOOKBACK_DAYS:
        raise ValueError("历史数据不足")
    
    current_price = hist['Close'][-1]
    ma = hist['Close'].rolling(window=LOOKBACK_DAYS).mean().iloc[-1]
    threshold = ma * THRESHOLD_PERCENT

    print(f"当前价格: {current_price:.2f}")
    print(f"{LOOKBACK_DAYS}日均线: {ma:.2f}")
    print(f"买入阈值（{THRESHOLD_PERCENT*100}%）: {threshold:.2f}")

    return current_price < threshold, current_price, ma, threshold

def send_email(subject, body):
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = EMAIL_USER
    msg['To'] = TO_EMAIL

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASS)
        server.send_message(msg)
    print("✅ 邮件已发送")

def main():
    try:
        is_low, price, ma, th = get_low_signal()
        date_str = datetime.now().strftime("%Y-%m-%d")
        if is_low:
            subject = f"【买入提醒】{ETF_TICKER} 当前处于低位！"
            body = f"""
            日期: {date_str}
            当前价格: ${price:.2f}
            {LOOKBACK_DAYS}日均线: ${ma:.2f}
            买入阈值（{THRESHOLD_PERCENT*100}%）: ${th:.2f}

            建议考虑逢低布局。
            """
            send_email(subject, body)
        else:
            print(f"📅 {date_str} - 未达买入条件，继续观望。")
    except Exception as e:
        print(f"❌ 错误: {e}")

if __name__ == "__main__":
    main()