# Auto Comment Generator for X Post Link

Script ini membuat komentar otomatis dari link postingan `x.com`.

## Aturan
- Jika bahasa postingan **Inggris**, komentar akan **Inggris**.
- Jika bahasa postingan **Indonesia**, komentar akan **Indonesia**.
- Panjang komentar selalu **minimal 8 kata** dan **maksimal 15 kata**.

## Menjalankan
```bash
python3 auto_comment.py "https://x.com/username/status/1234567890"
```

Jika link tidak bisa diambil (misalnya diblokir), gunakan teks postingan langsung:
```bash
python3 auto_comment.py "https://x.com/username/status/123" --text "Ini contoh postingan bahasa Indonesia yang menjelaskan sesuatu"
```
