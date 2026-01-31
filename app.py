import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

# -----------------------------------------------------------------------------
# 1. SAYFA YAPILANDIRMASI
# -----------------------------------------------------------------------------
st.set_page_config(page_title="Tarım Sigortası Ekonomik Analiz", layout="wide", page_icon="🌾")

st.title("🌾 Tarım Sigortası Karar Destek Sistemi")
st.markdown("---")

# Sekmeler
tab1, tab2 = st.tabs(["📊 TEKNİK MODEL (Aktüeryal Hesap)", "🚜 ÜRETİCİ EKONOMİSİ (Karar Analizi)"])

# -----------------------------------------------------------------------------
# SEKME 1: TEKNİK MODEL (Excel Mantığı - Değişmedi)
# -----------------------------------------------------------------------------
with tab1:
    st.header("Aktüeryal Fon ve Risk Analizi")
    st.info("Bu modül, sigorta sisteminin teknik sürdürülebilirliğini analiz eder (Excel Replikasyonu).")
    
    col_t1, col_t2 = st.columns([1, 2])
    
    with col_t1:
        st.subheader("Teknik Parametreler")
        p_val = st.number_input("Yıllık Teknik Prim (TL)", value=49.63, step=1.0, format="%.2f", key="t1_p")
        rate_pct = st.number_input("Değer Artış Katsayısı (q-1) %", value=15.0, step=0.5, format="%.1f", key="t1_r")
        years_count = st.slider("Projeksiyon Süresi (Yıl)", 1, 30, 20, key="t1_y")
        hasar_ref = st.number_input("Referans Hasar Bedeli (TL)", value=4200, key="t1_h")
    
    i = rate_pct / 100.0
    q = 1 + i
    years = np.arange(1, years_count + 1)
    
    accumulated_fv = p_val * ((q ** years - 1) / i)
    remaining_terms = years_count - years + 1
    remaining_pv = p_val * ((1 - (q ** -remaining_terms)) / i)
    total_fund = accumulated_fv + remaining_pv
    
    df_tech = pd.DataFrame({
        "Yıl": years,
        "Yıllık Prim": [p_val] * years_count,
        "Birikimli Prim (FV)": accumulated_fv,
        "Risk Karşılığı (PV)": remaining_pv,
        "Toplam Fon": total_fund
    })

    with col_t2:
        fig1 = go.Figure()
        fig1.add_trace(go.Scatter(x=years, y=total_fund, name="Toplam Fon Büyüklüğü", line=dict(color='#00CC96', width=4)))
        fig1.add_trace(go.Scatter(x=years, y=accumulated_fv, name="Primlerin Gelecek Değeri", line=dict(color='#636EFA', width=3, dash='dash')))
        fig1.add_hline(y=hasar_ref, line_dash="dot", annotation_text="Hasar Limiti", line_color="red")
        fig1.update_layout(xaxis_title="Yıl", yaxis_title="TL", height=400, hovermode="x unified")
        st.plotly_chart(fig1, use_container_width=True)
    
    with st.expander("Teknik Veri Tablosu"):
        st.dataframe(df_tech.style.format("{:,.2f} TL"), use_container_width=True)

# -----------------------------------------------------------------------------
# SEKME 2: ÜRETİCİ EKONOMİSİ (YENİLENMİŞ - CSS İLE ZENGİNLEŞTİRİLMİŞ)
# -----------------------------------------------------------------------------
with tab2:
    # --- CSS TASARIMI ---
    st.markdown("""
    <style>
    .info-box {
        padding: 20px;
        background-color: #f8f9fa;
        border-left: 6px solid #2E86C1;
        border-radius: 5px;
        margin-bottom: 25px;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.05);
    }
    .info-title {
        color: #2E86C1;
        font-weight: bold;
        font-size: 1.2em;
        margin-bottom: 10px;
        display: flex;
        align-items: center;
    }
    .comparison-table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 10px;
    }
    .comparison-table th {
        text-align: left;
        color: #555;
        border-bottom: 2px solid #ddd;
        padding: 8px;
    }
    .comparison-table td {
        padding: 8px;
        border-bottom: 1px solid #eee;
        color: #333;
    }
    .highlight {
        font-weight: bold;
        color: #E74C3C;
    }
    </style>
    
    <div class="info-box">
        <div class="info-title">🧐 NEDEN BU MODELİ KULLANMALIYIM?</div>
        <p>
            Bu sekme, sadece <em>"matematiksel toplama"</em> yapmaz; bir ekonomist gözüyle 
            <strong>paranın zaman değerini</strong> ve <strong>vazgeçilen getiriyi</strong> analiz eder.
        </p>
        <table class="comparison-table">
            <tr>
                <th>ÖZELLİK</th>
                <th>TEMEL MODEL (Sekme 1)</th>
                <th>EKONOMİK MODEL (Buradasınız)</th>
            </tr>
            <tr>
                <td><strong>Bakış Açısı</strong></td>
                <td>Sigorta Şirketi / Aktüer</td>
                <td><strong>Çiftçi / Yatırımcı</strong></td>
            </tr>
            <tr>
                <td><strong>Maliyet Hesabı</strong></td>
                <td>Sadece Primlerin Toplamı</td>
                <td><strong>Fırsat Maliyeti</strong> (Primi altına/faize koysaydım ne olurdu?)</td>
            </tr>
            <tr>
                <td><strong>Para Değeri</strong></td>
                <td>Statik Hesap</td>
                <td><strong>Reel Değer</strong> (Enflasyon ve Getiri Farkı)</td>
            </tr>
             <tr>
                <td><strong>Sonuç</strong></td>
                <td>Fon Büyüklüğü</td>
                <td><strong>Kar/Zarar ve Yatırım Kaldıracı</strong></td>
            </tr>
        </table>
    </div>
    """, unsafe_allow_html=True)
    
    st.header("🛡️ Üretici Risk Yönetimi ve Fayda Analizi")
    st.divider()

    col_eco_input, col_eco_graph = st.columns([1, 2])

    with col_eco_input:
        st.subheader("📝 İşletme Verileri")
        
        # 1. Temel Girdiler
        f_prim = st.number_input("Yıllık Sigorta Primi (TL)", value=49.63, format="%.2f", help="Bugünkü poliçe bedeli")
        f_hasar = st.number_input("Korunan Varlık Değeri / Hasar (TL)", value=4200, help="Risk gerçekleşirse kaybedilecek tutar (Bugünkü değer)")
        
        st.markdown("---")
        
        # 2. Ekonomik Ortam
        st.subheader("📈 Ekonomik Beklenti")
        eko_oran = st.slider("Yıllık Değer Artışı (Enflasyon/Faiz) %", 0, 100, 25, 
                             help="Hem ürün fiyatlarının hem de paranın getirisinin yıllık ortalama artış hızı.")
        
        # 3. Süre ve Risk
        st.markdown("---")
        analyze_years = st.slider("Analiz Süresi (Yıl)", 1, 20, 10)
        risk_count = st.slider("Bu Sürede Beklenen Hasar Sayısı", 0, 5, 1)

    # --- EKONOMİST HESAPLAMA MOTORU ---
    
    years_arr = np.arange(1, analyze_years + 1)
    rate = eko_oran / 100.0
    growth_factor = 1 + rate

    # 1. Sigortalı Olmanın Maliyeti (Fırsat Maliyeti Dahil)
    cum_insurance_cost = []
    run_sum = 0
    nominal_premiums = [f_prim * (growth_factor ** (n-1)) for n in years_arr]
    
    for p in nominal_premiums:
        # Birikimli maliyet: Önceki bakiye de değerleniyor + yeni prim ekleniyor
        run_sum = (run_sum * growth_factor) + p
        cum_insurance_cost.append(run_sum)
        
    # 2. Sigortasız Olmanın Maliyeti (Risk Maliyeti)
    damage_future_values = [f_hasar * (growth_factor ** (n-1)) for n in years_arr]
    
    if risk_count > 0:
        avg_damage_cost = np.mean(damage_future_values) * risk_count
    else:
        avg_damage_cost = 0
        
    risk_trend_line = damage_future_values

    # --- GÖRSELLEŞTİRME ---
    with col_eco_graph:
        st.subheader("📉 Finansal Karşılaştırma Grafiği")
        
        fig2 = go.Figure()
        
        # Alan Grafiği: Kümülatif Sigorta Maliyeti
        fig2.add_trace(go.Scatter(
            x=years_arr, 
            y=cum_insurance_cost, 
            name="Sigorta Maliyeti (Fırsat Maliyeti Dahil)",
            mode='lines',
            line=dict(color='#2E86C1', width=3),
            fill='tozeroy',
            fillcolor='rgba(46, 134, 193, 0.15)'
        ))
        
        # Çizgi Grafik: Olası Hasar Bedeli
        fig2.add_trace(go.Scatter(
            x=years_arr, 
            y=risk_trend_line, 
            name="1 Adet Hasarın Bedeli (Yıllık)",
            mode='lines',
            line=dict(color='#E74C3C', width=3, dash='dash')
        ))
        
        fig2.update_layout(
            title="Ödenen Toplam Prim vs. Olası Tek Hasar Maliyeti",
            xaxis_title="Yıl",
            yaxis_title="TL (Gelecek Değer)",
            hovermode="x unified",
            legend=dict(orientation="h", y=1.1)
        )
        st.plotly_chart(fig2, use_container_width=True)
        
        # --- SONUÇ KARTLARI ---
        break_even_year = "Yok (Avantajlı)"
        for i, (cost, dam) in enumerate(zip(cum_insurance_cost, risk_trend_line)):
            if cost > dam:
                break_even_year = f"{i+1}. Yıl"
                break
        
        st.markdown("#### 💡 Ekonomist Yorumu")
        
        col_res1, col_res2, col_res3 = st.columns(3)
        
        # 1. Kaldıraç Oranı
        leverage = f_hasar / f_prim if f_prim > 0 else 0
        col_res1.metric(
            label="Sigorta Kaldıracı", 
            value=f"1 : {leverage:.0f}", 
            help="1 TL'lik prim ödemesi ile kaç TL'lik varlığı koruyorsunuz?"
        )
        
        # 2. Net Fayda
        final_ins_cost = cum_insurance_cost[-1]
        final_risk_cost = avg_damage_cost if risk_count > 0 else 0
        advantage = final_risk_cost - final_ins_cost
        
        if risk_count == 0:
            col_res2.metric("Net Sonuç", "GÜVENCE", delta="Risk Yok", delta_color="off")
            st.info(f"✅ **Huzur Payı:** {analyze_years} yıl boyunca hiç hasar yaşanmasa bile, bu süre zarfında toplam **{final_ins_cost:,.0f} TL** (değerlenmiş) maliyetle işletmenizin iflas riskini sıfırladınız.")
            
        elif advantage > 0:
            roi = (advantage / final_ins_cost) * 100
            col_res2.metric("Net Ekonomik Fayda", f"{advantage:,.0f} TL", delta=f"%{roi:.0f} Getiri")
            col_res3.metric("Kırılma Noktası", break_even_year)
            
            st.success(f"""
            ✅ **KARAR: SİGORTA MANTIKLI**
            
            * **Analiz:** {analyze_years} yıl içinde **{risk_count} kez** hasar yaşamanız durumunda, sigorta size cebinizden çıkacak paraya göre **% {roi:.0f} tasarruf** sağlıyor.
            * **Kaldıraç Etkisi:** 1 TL'lik prim ödemesi, {leverage:.0f} TL'lik sermayenizi koruyor.
            """)
            
        else:
            col_res2.metric("Net Maliyet Farkı", f"{abs(advantage):,.0f} TL", delta="Negatif", delta_color="inverse")
            col_res3.metric("Kırılma Noktası", break_even_year)
            
            st.warning(f"""
            ⚠️ **KARAR: RİSKİ GÖZDEN GEÇİRİN**
            
            * **Analiz:** {analyze_years} yılda sadece {risk_count} hasar bekleniyorsa, ödenen birikimli primler hasar maliyetini aşıyor ({break_even_year} itibariyle).
            * **Not:** Eğer {f_hasar:,.0f} TL'lik bir hasar sizi iflas ettirecekse, maliyete bakılmaz.
            """)
