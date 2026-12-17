"""Ambil data harian saham IDX dari Yahoo Finance (kode .JK) dan simpan ke eod.csv.

Pakai:  pip install yfinance pandas
        python fetch_eod.py tickers.txt 120
tickers.txt berisi satu kode per baris (BBCA, TLKM, ...). Angka kedua adalah jumlah hari kalender.

Catatan: ini sumber tidak resmi. Pakai untuk keperluan pribadi dan cek syarat penggunaan
Yahoo sebelum menampilkan ulang datanya ke publik. Untuk data resmi, gunakan lisensi BEI/redistributor.
"""
import sys
import pandas as pd
import yfinance as yf

path = sys.argv[1] if len(sys.argv) > 1 else "tickers.txt"
days = int(sys.argv[2]) if len(sys.argv) > 2 else 120
tickers = [t.strip().upper() for t in open(path) if t.strip()]

rows = []
for i in range(0, len(tickers), 50):
    chunk = [t + ".JK" for t in tickers[i:i + 50]]
    if len(chunk) == 1:  # yfinance mengubah format kolom untuk satu kode
        chunk.append("TLKM.JK" if chunk[0] != "TLKM.JK" else "BBCA.JK")
    df = yf.download(chunk, period=f"{days}d", interval="1d", auto_adjust=False,
                     group_by="ticker", threads=True, progress=False)
    for t in chunk:
        try:
            d = df[t].dropna(subset=["Close"])
        except KeyError:
            continue
        for idx, r in d[d["Volume"] > 0].iterrows():
            rows.append((t[:-3], idx.strftime("%Y-%m-%d"), r["Open"], r["High"],
                         r["Low"], r["Close"], int(r["Volume"])))

out = pd.DataFrame(rows, columns=["kode", "tanggal", "open", "high", "low", "close", "volume"])
out = out[out["kode"].isin(tickers)].drop_duplicates(["kode", "tanggal"])
if out.empty:
    sys.exit("Tidak ada data yang berhasil diambil, eod.csv tidak ditimpa.")
out.to_csv("eod.csv", index=False)
print(len(out), "baris disimpan ke eod.csv")
