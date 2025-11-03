import streamlit as st
import pandas as pd
from datetime import timedelta

# --- Konfigurasi halaman ---
st.set_page_config(page_title="Dashboard Mapping Outlet Magetan", layout="wide")

# --- Load semua sheet Excel ---
try:
    xls = pd.ExcelFile("Data Mapping Outlet Magetan(1).xlsx")
except FileNotFoundError:
    st.error("File Excel tidak ditemukan! Pastikan file ada di folder yang sama dengan script ini.")
    st.stop()
except ImportError:
    st.error("Library 'openpyxl' belum terinstal. Jalankan: pip install openpyxl")
    st.stop()

# --- Gabungkan semua sheet menjadi satu dataframe ---
df_list = []
for sheet_name in xls.sheet_names:
    temp = pd.read_excel(xls, sheet_name=sheet_name)
    temp.columns = temp.columns.str.strip()
    temp = temp.loc[:, ~temp.columns.duplicated()]  # hapus kolom duplikat
    temp = temp.rename(columns={"Jadwal": "Tanggal", "Nama": "Outlet", "Maps": "LinkMaps"})
    temp["Tanggal"] = pd.to_datetime(temp["Tanggal"], errors="coerce")
    temp["Kecamatan"] = sheet_name
    df_list.append(temp)

df = pd.concat(df_list, ignore_index=True)

# --- Geser tanggal ---
st.sidebar.header("Kontrol Waktu")
offset = st.sidebar.slider("Geser semua tanggal (hari):", -30, 30, 0)
df["Tanggal_Geser"] = df["Tanggal"] + timedelta(days=offset)

# --- STEP 1: Filter Kecamatan ---
st.sidebar.header("Filter Kecamatan")
kecamatan_options = df["Kecamatan"].unique().tolist()
selected_kecamatan = st.sidebar.multiselect(
    "Pilih kecamatan:",
    options=kecamatan_options,
    default=None
)

if not selected_kecamatan:
    st.info("Silakan pilih kecamatan terlebih dahulu untuk melihat outlet.")
    st.stop()

# Filter dataframe berdasarkan kecamatan terpilih
filtered_kec = df[df["Kecamatan"].isin(selected_kecamatan)]

# --- Tampilkan semua outlet di kecamatan terpilih (belum difilter tanggal) ---
st.title("📊 Dashboard Mapping Outlet Magetan")
with st.expander("📋 Semua Outlet di Kecamatan yang Dipilih (belum difilter tanggal)"):
    filtered_all_outlet = filtered_kec.loc[:, ~filtered_kec.columns.duplicated()]
    display_columns_all = ["Kecamatan", "Outlet", "LinkMaps"]
    filtered_all_outlet_display = filtered_all_outlet[display_columns_all].copy()
    filtered_all_outlet_display["Link Maps"] = filtered_all_outlet_display["LinkMaps"].apply(
        lambda x: f"[📍 Arah ke Outlet](https://www.google.com/maps/dir/?api=1&destination={x})" if pd.notna(x) else "-"
    )
    filtered_all_outlet_display = filtered_all_outlet_display[["Kecamatan", "Outlet", "Link Maps"]]
    st.dataframe(filtered_all_outlet_display, use_container_width=True)

# --- STEP 2: Filter Tanggal setelah kecamatan dipilih ---
st.sidebar.header("Filter Tanggal")
min_date, max_date = filtered_kec["Tanggal_Geser"].min(), filtered_kec["Tanggal_Geser"].max()
selected_date = st.sidebar.date_input(
    "Pilih tanggal:",
    value=min_date.date(),
    min_value=min_date.date(),
    max_value=max_date.date()
)

# Filter dataframe berdasarkan tanggal
filtered_display = filtered_kec[filtered_kec["Tanggal_Geser"].dt.date == selected_date]

st.markdown(f"### Outlet yang Harus Dikunjungi pada {selected_date.strftime('%d %B %Y')}")

if not filtered_display.empty:
    filtered_display = filtered_display.loc[:, ~filtered_display.columns.duplicated()]
    display_columns = ["Tanggal_Geser", "Kecamatan", "Outlet", "LinkMaps"]
    filtered_display = filtered_display[display_columns].copy()

    # Format tanggal
    filtered_display["Tanggal"] = filtered_display["Tanggal_Geser"].dt.strftime("%d-%m-%Y")

    # Link Maps clickable
    filtered_display["Link Maps"] = filtered_display["LinkMaps"].apply(
        lambda x: f"[📍 Arah ke Outlet](https://www.google.com/maps/dir/?api=1&destination={x})" if pd.notna(x) else "-"
    )

    filtered_display = filtered_display[["Tanggal", "Kecamatan", "Outlet", "Link Maps"]]

    st.dataframe(filtered_display, use_container_width=True)
else:
    st.warning("Tidak ada outlet pada tanggal ini di kecamatan yang dipilih.")

# --- Ringkasan per kecamatan ---
st.markdown("### 📍 Ringkasan Jumlah Outlet per Kecamatan")
kecamatan_summary = filtered_kec.groupby("Kecamatan")["Outlet"].count().reset_index()
kecamatan_summary = kecamatan_summary.rename(columns={"Outlet": "Jumlah Outlet"})
st.dataframe(kecamatan_summary, use_container_width=True)

# --- Catatan ---
st.markdown("---")
st.caption("Dibuat dengan ❤ menggunakan Streamlit | Data: Mapping Outlet Magetan")