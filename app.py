import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import math
from st_supabase_connection import SupabaseConnection

st.title("Aplikasi Visualisasi Data Tanamin 🌱")
st.write("Selamat datang di aplikasi visualisasi data lingkungan!")

# Tampilkan gambar Mangroves.jpg
try:
    st.image("Mangroves.jpg", use_container_width=True, caption="🌿 Program Penanaman Mangrove untuk Pelestarian Lingkungan")
except Exception as e:
    st.warning(f"Gambar Mangroves.jpg tidak ditemukan: {e}")

# Koneksi ke Supabase menggunakan st.connection
@st.cache_resource
def init_connection():
    """Initialize Supabase connection"""
    try:
        conn = st.connection("supabase", type=SupabaseConnection)
        return conn
    except Exception as e:
        st.error(f"Error initializing Supabase connection: {e}")
        return None

# Load data dari Supabase
@st.cache_data(ttl=600)  # Cache untuk 10 menit
def load_data():
    """Load data from Supabase donasi table"""
    try:
        conn = init_connection()
        if conn is None:
            return pd.DataFrame()
        
        # Query data dari tabel donasi menggunakan st-supabase-connection
        # Menggunakan table().select().execute() sesuai dengan API terbaru
        response = conn.table("donasi").select("*").execute()
        
        # Convert ke DataFrame
        if response and response.data:
            df = pd.DataFrame(response.data)
            # Pastikan kolom yang diperlukan ada
            if all(col in df.columns for col in ['donor', 'amount', 'campaign', 'donated_at']):
                # Sort by donated_at
                df['donated_at'] = pd.to_datetime(df['donated_at'])
                df = df.sort_values('donated_at').reset_index(drop=True)
                return df
            else:
                st.error("Kolom yang diperlukan tidak ditemukan di database")
                return pd.DataFrame()
        else:
            return pd.DataFrame()
    except Exception as e:
        st.error(f"Error loading data from Supabase: {e}")
        return pd.DataFrame()

# Load data dari database
data_raw = load_data()

if not data_raw.empty:
    # Ambil 10 baris data pertama
    data_10 = data_raw.head(10).copy()
    
    # Agregasi data berdasarkan kampanye untuk beberapa visualisasi
    data_agregasi = data_raw.groupby('campaign')['amount'].sum().reset_index()
    data_agregasi.columns = ['Kampanye', 'Total Donasi']
    
    # Mapping lokasi untuk map
    lokasi_map = {
        'Reboisasi': {'lat': -1.27, 'lon': 116.83, 'nama': 'Balikpapan'},
        'Penanaman Mangrove': {'lat': -1.10, 'lon': 117.00, 'nama': 'Samboja'},
        'Pembersihan Pantai': {'lat': -0.50, 'lon': 117.25, 'nama': 'Mahakam'}
    }
    
    st.subheader("📊 Data Donasi dari Database (10 Baris)")
    st.write(f"**Total data yang ditampilkan: {len(data_10)} baris**")
    st.dataframe(data_10[['donor', 'amount', 'campaign', 'donated_at']])
    
    # Tampilkan daftar semua donor untuk verifikasi
    st.write("**Daftar semua donor:**", ", ".join(data_10['donor'].tolist()))
    
    st.subheader("📈 Visualisasi Data Donasi")
    
    # Dropdown untuk memilih jenis visualisasi
    tipe_visualisasi = st.selectbox(
        "Pilih jenis visualisasi:",
        ["Pie Chart", "Area Chart", "Bar Chart", "Line Chart", "Map"]
    )
    
    # Visualisasi berdasarkan pilihan
    if tipe_visualisasi == "Pie Chart":
        # Pie chart berdasarkan kampanye (agregasi)
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.pie(data_agregasi["Total Donasi"], labels=data_agregasi["Kampanye"], autopct="%1.1f%%", startangle=90)
        ax.set_title("Distribusi Donasi per Kampanye")
        st.pyplot(fig)
        
    elif tipe_visualisasi == "Area Chart":
        # Area chart berdasarkan 10 data individual - menggunakan matplotlib
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.fill_between(range(len(data_10)), data_10['amount'], alpha=0.5, color='green')
        ax.plot(range(len(data_10)), data_10['amount'], marker='o', color='darkgreen', linewidth=2)
        ax.set_xticks(range(len(data_10)))
        ax.set_xticklabels(data_10['donor'], rotation=45, ha='right')
        ax.set_ylabel('Donasi (Rp)')
        ax.set_title('Area Chart - Donasi per Donor (10 Data)')
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)
        
    elif tipe_visualisasi == "Bar Chart":
        # Bar chart berdasarkan 10 data individual - menggunakan matplotlib
        fig, ax = plt.subplots(figsize=(12, 6))
        bars = ax.bar(range(len(data_10)), data_10['amount'], color='green', alpha=0.7)
        ax.set_xticks(range(len(data_10)))
        ax.set_xticklabels(data_10['donor'], rotation=45, ha='right')
        ax.set_ylabel('Donasi (Rp)')
        ax.set_title('Bar Chart - Donasi per Donor (10 Data)')
        ax.grid(True, alpha=0.3, axis='y')
        # Tambahkan label nilai di atas bar
        for i, (bar, amount) in enumerate(zip(bars, data_10['amount'])):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height(), 
                   f'{amount:.0f}', ha='center', va='bottom', fontsize=9)
        plt.tight_layout()
        st.pyplot(fig)
        
    elif tipe_visualisasi == "Line Chart":
        # Line chart berdasarkan 10 data individual - menggunakan matplotlib
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.plot(range(len(data_10)), data_10['amount'], marker='o', linewidth=2, markersize=8, color='green')
        ax.set_xticks(range(len(data_10)))
        ax.set_xticklabels(data_10['donor'], rotation=45, ha='right')
        ax.set_ylabel('Donasi (Rp)')
        ax.set_title('Line Chart - Donasi per Donor (10 Data)')
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)
        
    elif tipe_visualisasi == "Map":
        # Map berdasarkan lokasi kampanye dari 10 data - setiap donor punya titik sendiri
        data_peta = []
        for idx, row in data_10.iterrows():
            kampanye = row['campaign']
            donor = row['donor']
            if kampanye in lokasi_map:
                base_lat = lokasi_map[kampanye]['lat']
                base_lon = lokasi_map[kampanye]['lon']
                
                # Tambahkan variasi kecil pada koordinat untuk setiap donor
                # agar semua 10 titik terlihat terpisah di map
                # Variasi sekitar 0.01-0.02 derajat (sekitar 1-2 km)
                # Gunakan index untuk membuat pola variasi yang konsisten
                angle = (idx * 2 * math.pi) / 10  # Distribusi melingkar
                radius = 0.015 * (1 + (idx % 3) * 0.3)  # Radius berbeda untuk variasi
                offset_lat = radius * math.cos(angle)
                offset_lon = radius * math.sin(angle)
                
                data_peta.append({
                    'lat': base_lat + offset_lat,
                    'lon': base_lon + offset_lon,
                    'donor': donor,
                    'campaign': kampanye,
                    'amount': row['amount']
                })
        
        if data_peta:
            df_map = pd.DataFrame(data_peta)
            # Tampilkan map dengan semua 10 titik
            st.map(df_map[['lat', 'lon']])
            
            # Tampilkan informasi detail tentang titik-titik di map
            st.subheader("📍 Detail Lokasi Donasi (10 Titik)")
            st.dataframe(df_map[['donor', 'campaign', 'amount', 'lat', 'lon']], use_container_width=True)
            
            st.info(f"**Total titik di peta: {len(df_map)}** - Setiap donor memiliki titik lokasi sendiri")
        else:
            st.warning("Data lokasi tidak tersedia untuk ditampilkan di peta")
    
    # Statistik ringkasan
    st.subheader("📊 Statistik Ringkasan (10 Data)")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Donasi", f"Rp {data_10['amount'].sum():,.0f}")
    with col2:
        st.metric("Rata-rata Donasi", f"Rp {data_10['amount'].mean():,.0f}")
    with col3:
        st.metric("Jumlah Data", len(data_10))
    
    # Footer dengan gambar Mangroves
    st.markdown("---")
    st.subheader("🌿 Tentang Program Penanaman Mangrove")
    col1, col2 = st.columns([1, 1])
    with col1:
        st.write("""
        **Manfaat Program:**
        - ✅ Pelestarian ekosistem mangrove
        - ✅ Pencegahan abrasi pantai
        - ✅ Peningkatan kualitas udara
        - ✅ Habitat bagi biota laut
        - ✅ Mitigasi perubahan iklim
        """)
    with col2:
        try:
            st.image("Mangroves.jpg", use_container_width=True, caption="Ekosistem Mangrove yang Dilestarikan")
        except:
            pass
        
else:
    st.warning("Tidak ada data yang dapat dimuat dari database. Pastikan database sudah terhubung dan berisi data.")