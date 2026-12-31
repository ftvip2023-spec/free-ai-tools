# FTVIP Booking — Arketa ka muft badal

Ye chhoti si local web app hai jo Arketa ($59/mahina) ke bunyadi kaam muft mein karti hai.
Internet nahi chahiye, paisay nahi lagtay, koi account nahi banana.
Sirf Python standard library aur sqlite istemal hotay hain.

## Chalana kaise hai

Terminal mein ye ek line chalao:

```bash
python3 ~/workspace/tools/ftvip-booking/app.py
```

Phir browser mein ye kholo:

```
http://127.0.0.1:8765
```

Band karne ke liye terminal mein `Ctrl+C` dabao.
Data isi folder ki `booking.db` file mein save hota hai, is liye band karke dobara kholo to sab waisa hi milega.

## Is mein kya kya hai

- **Classes/Appointments** — class ya appointment banao, waqt, capacity (kitne log) aur price rakho.
- **Clients** — client ka naam, phone aur email add karo.
- **Bookings/Waitlist** — client ko class mein book karo. Class full ho jaye to booking khud waitlist mein chali jati hai.
- **Packages/Membership** — client ke liye package banao, maslan 10 sessions wala, amount ke saath.
- **Payments** — payment ka record rakho: amount, tareeqa (cash/bank/raast) aur note.
  Ye sirf record hai, asal online payment is se nahi hota. Paisay apne bank/Raast se lo, yahan sirf likh lo.

## Kis kaam ke liye

- Quran teaching ki classes aur students ki booking
- Furniture ke customer appointments
- Content/modelling ke shoots ki booking
- Koi bhi class, session ya appointment wala kaam

## Note

- Ye sirf tumhare apne computer par chalta hai, bahar kisi ko nazar nahi aata.
- `booking.db` file ki copy bana lo to data ka backup ban jayega.
