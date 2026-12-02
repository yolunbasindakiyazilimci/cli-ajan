# 🤖 Yolun Başındaki Yazılımcı — CLI Ajan

Terminal üzerinden çalışan, AI destekli komut satırı ajanı. Kullanıcı kendi AI API anahtarını girer.

📺 **YouTube:** [Yolun Başındaki Yazılımcı](https://www.youtube.com/@yolunba%C5%9F%C4%B1ndakiyaz%C4%B1l%C4%B1mc%C4%B1)

## ✨ Özellikler
- 💬 İnteraktif AI sohbet (terminal üzerinden)
- 🔑 Kendi API anahtarınızı kullanın (OpenAI, Groq, Together vb.)
- 📁 Dosya okuma, klasör listeleme
- ⚡ Terminal komutu çalıştırma (onay ile)
- 🎨 Renkli terminal arayüzü (rich)
- 💾 Sohbet geçmişi kaydetme
- ⚙️ Kolay ayarlar menüsü

## 🚀 Kurulum

```bash
git clone https://github.com/yolunbasindakiyazilimci/cli-ajan.git
cd cli-ajan
pip install -r requirements.txt
python main.py
```

## 📝 Kullanım

İlk çalıştırmada API key, base URL ve model sorulur. Sonra sohbet başlar.

**Komutlar:**
- `/yardim` — Yardım menüsü
- `/temizle` — Sohbet geçmişini temizle
- `/ayarlar` — API ayarlarını değiştir
- `/cikis` — Çıkış

**Araç Kullanımı:**
AI'ya "C:\\test.txt dosyasını oku" gibi isteklerde bulunun. AI arac kullanmak istediğinde onay sorar.

## 🔑 Desteklenen API'ler
- OpenAI (gpt-4o, gpt-4o-mini)
- Groq (llama-3, mixtral) — ücretsiz tier
- Together AI
- Herhangi bir OpenAI-uyumlu endpoint

## 🛡️ Güvenlik
- API anahtarı yalnızca yerel olarak `~/.yby_ajan/config.json` dosyasında saklanır
- Terminal komutları çalıştırmadan önce onay sorar
- Kişisel dosyalar korunur

## 📝 Lisans
MIT License

## 👤 Geliştirici
**Yolun Başındaki Yazılımcı** — 15 yaşında, sıfırdan yazılım öğrenen biri.