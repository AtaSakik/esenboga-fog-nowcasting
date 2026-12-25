---
title: Ankara Esenboğa Havalimanı'nda Sis ve Düşük Görüş Koşullarının Açıklanabilir Makine Öğrenmesiyle Kısa Vadeli Tahmini
authors: Ata Sakik
abstract: Ankara Esenboğa Havalimanı'ndaki (LTAC) sis gözlemlerinin yarısından fazlasında pist görüş mesafesi 350 m ya da daha azdır. Havalimanı için daha önce kurulan makine öğrenmesi modellerinde tahminin kaç saat önceden verildiği belirtilmemiş, sonuçlar resmî tahminlerle karşılaştırılmamıştır. Bu çalışmada 2005–2026 yıllarının METAR/SPECI rasatları kullanılarak görüşün 1000 m'nin altına inmesi 1, 3 ve 6 saat önceden tahmin edildi. On üç model aynı kurallarla eğitildi ve eğitimde kullanılmayan dört sis sezonunda sınandı. En iyi modellerin kritik başarı indeksi (CSI) 1, 3 ve 6 saat için 0,73, 0,47 ve 0,34'tür. Havanın değişmeyeceğini varsayan kalıcılık tahmininde bu değerler 0,65, 0,32 ve 0,13'te kalmıştır ve aradaki fark, 1 saatlik analog tahmin dışında istatistiksel olarak anlamlıdır. LightGBM, 1 saatte resmî TREND tahminini de 0,106 farkla geçti. SHAP analizine göre 1 saatlik tahmini o anki nem ve görüş belirler, 6 saatlik tahminde ise Güneş'in konumu ile önceki saatlerin nemi ağırlık kazanır. Sistem 29 Ekim 2026'dan beri gerçek zamanlı çalışmaktadır. İlk 46 günde yaşanan beş düşük görüş olayının üçü için önceden uyarı verdi, bir kar yağışını ise kaçırdı. Bu dönemde 2–6 saatlik tahminler kalıcılıktan iyi sonuç verdi, ancak beş olay bu farkı istatistiksel olarak göstermeye yetmemektedir.
keywords: Açıklanabilir yapay zekâ, düşük görüş, gradyan artırma, havacılık meteorolojisi, kısa vadeli tahmin, makine öğrenmesi, METAR, pist görüş mesafesi, sis.
footnote: Bu çalışma, Ankara Üniversitesi Yazılım Mühendisliği Bölümü YMH453 Makine Öğrenmesi dersinin 2026–2027 güz dönemi projesi olarak hazırlanmıştır. Veri seti, kaynak kod, eğitilmiş modeller ve web uygulaması https://github.com/AtaSakik/esenboga-fog-nowcasting adresindedir.
 A. Sakik, Ankara Üniversitesi Yazılım Mühendisliği Bölümü 4. sınıf öğrencisidir, Ankara, Türkiye (öğrenci no. 25290085; e-posta: atasakik0077@hotmail.com).
header: YMH453 MAKİNE ÖĞRENMESİ DÖNEM PROJESİ, ANKARA ÜNİVERSİTESİ, 2026
bio: Ata Sakik|Ankara Üniversitesi Yazılım Mühendisliği Bölümü'nde 4. sınıf lisans öğrencisidir. Pilotluk okumak istemektedir ve bu çalışmanın konusunu havacılığa olan ilgisi nedeniyle seçmiştir. Makine öğrenmesi ve bunun havacılık meteorolojisindeki uygulamalarıyla ilgilenmektedir.
---
# Giriş

Sis, yer seviyesinde görüşün 1000 m'nin altına inmesidir ve havacılığı en çok aksatan hava olaylarından biridir [@gultepe2007; @haeffelin2010]. Görüş ya da pist görüş mesafesi (RVR) aletli iniş sisteminin (ILS) izin verdiği sınırın altına düştüğünde havalimanı düşük görüş prosedürlerine geçer. Saatlik iniş sayısı azalır, gecikmeler başlar ve bazı uçuşlar başka meydanlara yönlendirilir [@kneringer2019; @dalmau2025].

Esenboğa (LTAC) bu sorunu her kış yaşayan bir havalimanıdır. Çamalan vd. [@camalan2010] 2000–2009 rasatlarını inceleyerek sislerin yaklaşık %89'unun ekim–şubat arasına düştüğünü bulmuş ve havalimanı için sis tahmin modelleri geliştirilmesini önermiştir. Koyuncu vd. [@koyuncu2022] ise 2011–2020 döneminde 802 saat sis saymış, Aralık 2019'daki tek bir olayın yaklaşık üç gün sürdüğünü bildirmiştir.

Esenboğa'da hava yarım saatte bir METAR ile raporlanır; tahminci bu raporun sonuna iki saatlik kısa bir tahmin (TREND) ekler, günde dört kez de 24 saatlik meydan tahmini (TAF) yayımlar. Bunların yanında çok basit bir rakip daha vardır: şu an sis varsa bir saat sonra da vardır. Kalıcılık (persistence) denen bu varsayım kısa sürelerde iyi çalışır, çünkü art arda gelen rasatlar çoğunlukla birbirine benzer. Bir sis modelinin işe yarayıp yaramadığı da ancak bu üç tahminle karşılaştırıldığında anlaşılır.

Esenboğa için makine öğrenmesi daha önce üç çalışmada denenmiştir [@akbayir2017; @oguz2019; @akbayir2025]. Bu çalışmaların hiçbirinde tahminin kaç saat sonrasına ait olduğu yazmaz, kalıcılıkla ya da resmî tahminlerle bir karşılaştırma da bulunmaz (Bölüm II-A). Bu nedenle üç soru açık kalmıştır. Yalnızca havalimanının kendi rasatlarına bakarak sis kaç saat önceden görülebilir? Böyle bir model, tahmincinin zaten verdiği tahminden iyi midir? Bu iş için hangi model uygundur?

Bu makale üç soruyu 21,8 yıllık veriyle yanıtlamaktadır. Taradığımız kaynaklara göre özgün yönleri şunlardır:

1) Esenboğa'da sis ilk kez bir makine öğrenmesi modeliyle belirli öngörü süreleri (1, 3 ve 6 saat) için tahmin edilmiş ve her sonuç kalıcılıkla karşılaştırılmıştır. Havalimanı için kurulan önceki modellerde bu iki bilgi de yoktur [@akbayir2017; @oguz2019; @akbayir2025].

2) Önceki Esenboğa modelleri 5–10 yıllık kayıtlara dayanır. Biz 2005–2026 arasındaki 385 018 rasadı çözümledik, arşivde sonradan yeniden oluşturulmuş kayıtları ayıkladık ve sis istatistiklerini yayımlanmış klimatolojiyle karşılaştırarak denetledik. Veri seti kodla birlikte herkese açıktır.

3) Tahminler, aynı anda geçerli olan resmî TREND ve TAF ile karşılaştırılmıştır. TREND'i ölçüt alan bulabildiğimiz tek makine öğrenmesi çalışması, Slovakya'daki Poprad-Tatry Havalimanı için yapılmış 30 dakikalık tahmindir [@bartok2022].

4) Lojistik regresyondan Transformer'a kadar on üç model aynı veri, bölümleme ve eşik kuralıyla çalıştırılmış, aralarındaki farkların anlamlı olup olmadığı sınanmıştır. Yayımlanmış çalışmalarda hedefler ve skorlar birbirinden farklı olduğu için sonuçlar yan yana konamamaktadır.

5) Esenboğa'da ILS kategorileri şimdiye kadar geçmişe dönük istatistik olarak incelenmiştir [@koyuncu2022; @tek2024]. Bu çalışmada kategori önceden tahmin edilmiş, sisin oluştuğu ve dağıldığı anlar da ayrı bir başlık altında değerlendirilmiştir.

6) Öngörü süresi uzadıkça modelin hangi bilgilere yöneldiği SHAP değerleriyle izlenmiştir.

7) Yakın tarihli bir derleme, bu tür modellerin havalimanlarında gerçek zamanlı kullanımının az araştırıldığını belirtir [@alves2025]. Geliştirdiğimiz sistem 29 Ekim 2026'dan beri yarım saatte bir tahmin yayımlamakta, ilk 46 günün sonuçları kaçırılan olaylarla birlikte verilmektedir.

Makalenin II. bölümünde önceki çalışmalar, III. bölümünde veri, IV. bölümünde yöntem anlatılmaktadır. Bulgular V. bölümde, tartışma VI. bölümdedir.

# İlgili Çalışmalar

## Esenboğa ve Türkiye'deki Çalışmalar

Esenboğa'nın sis klimatolojisi iyi bilinmektedir. Çamalan vd. [@camalan2010] sisli günlerin %75'inde radyasyon sisi görüldüğünü ve gözlemlerin çoğunda RVR'nin CAT III aralığına, yani 350 m'nin altına indiğini göstermiştir. Koyuncu vd. [@koyuncu2022] aynı incelemeyi 2011–2020 için yineleyerek Aralık 2019'daki uzun olayı durağan bir yüksek basınca ve yere yakın kuvvetli bir inversiyona bağlamıştır. Tek [@tek2024] altı havalimanında sisin başlama, kritik ve dağılma evrelerini CAT sınırlarına göre ayırmış, Esenboğa için en riskli saatleri 04:30–07:00 UTC olarak bulmuştur. Ülke genelinde ise Baltacı vd. [@baltaci2022] 105 istasyonun 2014–2019 kayıtlarını inceleyip radyasyon sisinin kışın iç ve doğu bölgelerde sık görüldüğünü bildirmiştir.

Tahmin çalışmaları daha yenidir. Akbayır [@akbayir2017] yüksek lisans tezinde 67 havalimanının 2011–2016 rasatlarına WEKA yazılımındaki beş sınıflandırıcıyı uygulamış, Esenboğa'da en iyi sonucu 0,743 başarı oranıyla BayesNet'ten almıştır. Oğuz ve Pekin [@oguz2019] sıcaklık, çiy noktası, basınç, rüzgâr ve nemden görüşü hesaplayan bir yapay sinir ağı kurmuştur. Ağın korelasyonu, eğitimle aynı yıllardan ayrılan 131 gözlemde 0,80 iken hiç görmediği 2016 ve 2017 yıllarında 0,41 ve 0,53'e düşmüştür. Akbayır [@akbayir2025] doktora tezinde konuyu Türkiye'deki bütün havalimanlarına genişletmiş ve 2015–2024 METAR'larıyla altı model kurmuştur. Esenboğa'da en yüksek belirleme katsayısını CatBoost (R² = 0,822), en düşüğünü LightGBM (0,555) vermiştir.

Bu çalışmalar Esenboğa rasatlarının görüş hakkında bilgi taşıdığını göstermiştir. Ancak üçünde de tahminin hangi ana ait olduğu belli değildir. Girdiler ile hedef aynı rasattan alınıyorsa model geleceği tahmin etmiyor, o anki görüşü nem ve rüzgârdan yeniden hesaplıyor demektir. Kalıcılık sonucu da verilmediğinden bu modellerin tahminciye ne kazandıracağı bilinmemektedir. Eskişehir'de ve Sabiha Gökçen'de lojistik regresyon [@aktas2009; @yilmaz2019], Atatürk'te Bayes ağı [@akbayir2016], Batman'da sis kararlılık indeksi [@deniz2024] denenmiştir.

## Havalimanlarında Kısa Vadeli Görüş Tahmini

Yalnızca yer rasatlarına dayanan tahmin fikri eskidir. Vislocky ve Fritsch [@vislocky1997] ABD'de çevre istasyonların rasatlarını kullanan bir regresyonun, 1, 3 ve 6 saatlik tahminlerde sayısal modele dayalı istatistiksel ürünü (MOS) geçtiğini göstermiştir. Leyton ve Fritsch [@leyton2003] daha sonra istasyon ağını sıklaştırmanın etkisine bakmıştır. Yapay sinir ağları önce Milano'da [@pasini2001], ardından Canberra'da [@fabbian2007] denenmiş, olasılık üretmek için de kullanılmıştır [@bremnes2007]. Canberra çalışması 44 yıllık kayda dayanır ve sisi 3 ile 18 saat arasında değişen sürelerde ayırt edebilmiştir. Rasatları sayısal model çıktısıyla birleştiren [@marzban2007] ve 15 yıllık topluluk tahminlerinden olasılık üreten [@herman2016] çalışmalar da vardır.

Bizim problemimize en yakın çalışmalar Viyana'da yapılmıştır. Kneringer vd. [@kneringer2019] düşük görüş prosedürü kategorilerini sıralı lojistik regresyonla 30 dakika ile 2 saat önceden tahmin etmiş, hem kalıcılığı hem insan tahmincileri geçmiştir. Aynı ekip karar ağaçlarına geçtiğinde sonuçlar daha da iyileşmiştir [@dietz2019a; @dietz2019b]. Dietz vd. [@dietz2019b], ilk iki saatte en çok yerel rasatların işe yaradığını, yedi saatten sonra ise sayısal hava tahmininin ağır bastığını da göstermiştir.

İspanya'da çalışan bir grup aynı soruna farklı biçimlerde yaklaşmıştır: RVR'nin regresyonla tahmini [@cornejo2017], sis, pus ve açık sınıflarının sıralı sınıflandırılması [@guijo2018], regresyon ile sınıflandırmanın karşılaştırılması [@castillo2022] ve yedi derin ağ mimarisinin birleştirilmesi [@pelaez2023]. Derin öğrenme tarafında havalimanı rasatlarıyla ya da iklim verisiyle eğitilen ağlar [@zhu2017; @ortega2023], LSTM [@miao2020] ve sayısal model alanlarını üç boyutlu evrişimle işleyen FogNet [@kamangir2021] örnek verilebilir.

Resmî tahminle karşılaştırma her çalışmada yapılmaz. Hansen [@hansen2007] analog sistemini 190 Kanada havalimanında bir yıl boyunca gerçek zamanlı çalıştırarak kalıcılık ve TAF ile karşılaştırmıştır. Paris'te bir topluluk sisteminin tahminleri tahmincilerinkiyle kıyaslanmış [@roquelaure2009], Melbourne'da ise tahminciler bir Bayes ağını kullanmaya başladıktan sonra tahminlerin belirgin biçimde iyileştiği sekiz yıllık kayıtla gösterilmiştir [@boneh2015]. Bartok vd. [@bartok2022] görüşün 300 m'nin altına inmesini 30 dakika önceden tahmin etmiş, isabet oranında ve F1'de TREND'i geçmiştir. Cerda Castillo [@cerda2025b] yalnızca METAR'la eğitilen XGBoost'un dört havalimanında, 3 saatlik tahminde TAF'tan çok daha fazla olay yakaladığını bildirmiştir. O çalışmada kalıcılık sonucu verilmediği için kazancın ne kadarının modelden geldiği bilinmemektedir.

## Doğrulama ve Açıklanabilirlik

Sis verisinde yüksek skor yanıltıcı olabilir. Vorndran vd. [@vorndran2022] sık kullanılan bloklu çapraz doğrulamanın başarıyı olduğundan yüksek gösterebildiğini, yüksek skorlu bir modelin de aslında yalnızca kalıcılığı taklit ediyor olabileceğini anlatır. Yazarların önerisi, veriyi zaman sırasına göre bölmek ve sisin oluşup dağıldığı anları ayrıca incelemektir. Biz de bu yolu izledik. Aynı ekibin sonraki çalışmasında ağaç modeline yumuşatılmış veri ve eğilim bilgisi verildiğinde F1 skoru 0,75'ten 0,88'e çıkmıştır [@schutz2024].

Tablo biçimli verilerde ağaç modelleri derin ağları hâlâ sıkça geçmektedir [@grinsztajn2022]. Sis için de böyle olup olmadığını aynı koşullarda denemeden söylemek zordur. Tahmincinin bir modele güvenmesi için ise modelin gerekçesini göstermesi gerekir [@mcgovern2019]. SHAP değerleri [@lundberg2017] bir tahmini özniteliklerin katkılarına ayırır ve ağaç modellerinde bu ayrım tam olarak hesaplanabilir [@lundberg2020]. Açıklanabilir artırma makinesi (EBM) gibi modeller de baştan okunabilir biçimde kurulur [@lou2013; @nori2019].

Tablo @tab:lit bu makaleye en yakın çalışmaları özetlemektedir. Son iki sütuna bakıldığında Esenboğa'daki boşluk görülür: havalimanını kapsayan üç çalışmada öngörü süresi de karşılaştırma ölçütü de verilmemiştir. Yapay zekâ tabanlı görüş tahmininin geneli için iki yeni derlemeye bakılabilir [@alves2025; @salcedo2025].

{{table:literature|page}}{#tab:lit}

# Çalışma Alanı ve Veri

## Esenboğa'nın Sis İklimi

Esenboğa (40,13° K, 32,99° D) şehir merkezinin yaklaşık 28 km kuzeydoğusunda, 953 m yükseklikteki bir platodadır. Uzun kış geceleri, sık görülen yüksek basınç ve kar örtüsü yerin soğumasını kolaylaştırır, cephe geçişlerinden sonra havada kalan nem de buna eklenince sis için gereken koşullar tamamlanır [@camalan2010; @koyuncu2022].

Sis burada bir kış olayıdır (Şekil @fig:clim). Görüşün 1000 m'nin altında olduğu gözlemlerin %94,6'sı ekim–şubat arasındadır. Sıklık aralıkta %4,3, ocakta %3,7 iken haziran–eylül arasında neredeyse hiç sis görülmez. Günün en sisli saati yerel saatle 08 (%2,8), en açık saati 15'tir.

Veri setini yayımlanmış klimatolojiyle karşılaştırdık. 2011–2020 için bulduğumuz 819,5 saat, Koyuncu vd.'nin [@koyuncu2022] aynı dönem için verdiği 802 saate yakındır. RVR'nin 350 m ve altında olduğu sis gözlemlerinin payı %55,5 olup bu değer Çamalan vd.'nin [@camalan2010] sislerin çoğunun CAT III aralığına düştüğü bulgusuyla uyuşur.

Toplam 537 sis olayının yarısı en çok 2 saat sürmüş, onda biri 9 saati bulmuş ya da geçmiş, en uzunu ise 35,5 saat devam etmiştir. Olayların çoğu bu kadar kısa olunca asıl soru sisin ne zaman başlayıp ne zaman biteceğine dönüşür. Sis yıllar içinde de azalmıştır: 2005–2012'de yılda yaklaşık 130 saat olan toplam süre, 2020–2025'te yaklaşık 50 saate inmiştir.

![page](climatology.png){#fig:clim} LTAC'nin sis iklimi, 2005–2026 (hâkim görüş < 1000 m). (a) Yıllık sisli saat sayısı. Gölgeli bölüm Koyuncu vd.'nin incelediği 2011–2020 dönemidir. (b) Yarım saatlik gözlemlerde sisin aylık sıklığı. (c) Ay ve yerel saate (UTC+3) göre sıklık.

## Rasatlar ve Resmî Tahminler

Çalışmada Ocak 2005–Ekim 2026 arasındaki yarım saatlik METAR'lar (her saatin 20. ve 50. dakikası, UTC) ile ara rasatlar (SPECI) kullanıldı. Rasat metinleri Iowa Environmental Mesonet (IEM) arşivinden indirildi [@iem]. Ancak arşivin eski yıllarındaki kayıtların bir bölümü özgün METAR değildir; NCEI'nin Integrated Surface Database arşivinden sonradan üretilmiş, RVR ve TREND gruplarını içermeyen ve görüşü mil adımlarıyla veren kayıtlardır. Bunları atarak oluşan boşlukları Ogimet'teki [@ogimet] özgün metinlerle doldurduk.

Her METAR'ın sonunda tahmincinin 2 saatlik TREND tahmini bulunur (NOSIG, BECMG ya da TEMPO). Geçmiş yılların TAF'larına ise güvenilir biçimde erişemedik. NOAA Aviation Weather Center [@awc] yalnızca son 30 günü verdiği için TAF karşılaştırması gerçek zamanlı dönemle sınırlı kaldı.

Rasatları okumak için WMO kodlarına [@wmo306] göre çalışan bir METAR/TAF çözücü yazdık. Çözücü görüşü, her pistin RVR'sini, hava olaylarını, bulutları, sıcaklık ve çiy noktasını, basıncı ve değişim gruplarını ayırır, "NO SIG" ya da "Q1 015" gibi sık yapılan yazım hatalarını da düzeltir. Kalite kontrolünde bozuk rasatlar çıkarıldı, fiziksel sınırların dışında kalan değerler ve tekil sıçramalar silindi. Veri setinin özeti Tablo @tab:data'dedir.

{{table:data_summary|col}}{#tab:data}

## Zaman Izgarası ve Tahmin Edilen Değişkenler

Rasatlar 30 dakikalık düzenli bir ızgaraya yerleştirildi. Bir ızgara anı $t$'deki durum, $(t-29\,\mathrm{dk},\,t]$ aralığında yayımlanan son rasattır. Böylece SPECI'ler hesaba katılmış, ancak hiçbir değer enterpolasyonla doldurulmamış ya da ileri taşınmamıştır. 382 607 dilimin %99,7'sinde gözlem vardır.

İki hedef tanımladık. Birincisi sistir: $t+h$ anında hâkim görüşün 1000 m'nin altında olması [@icao_annex3]. Bu tanım görüşü neyin düşürdüğüne bakmaz. Görüşün 1000 m'nin altında olduğu dilimlerin %85,1'inde rasatta sis kodu, %4,0'ında kar vardır. İkinci hedef, pistlerdeki en düşük RVR'ye göre ILS kategorisidir: 550 m ve üzeri (CAT I ya da daha iyi), 350–550 m (CAT II) ve 350 m'nin altı (CAT III). Bu sınırları Çamalan vd. [@camalan2010] de LTAC için kullanmıştır ve sınırlar ICAO belgeleriyle uyumludur [@icao_doc9365; @icao_doc9328]. Bugünkü CAT II alt sınırı 300 m olduğundan 350 m biraz temkinli bir seçimdir.

RVR yalnızca görüş ya da RVR 1500 m'nin altına indiğinde raporlandığı için RVR grubu olmayan ve görüşü 1500 m ya da daha fazla olan dilimler ilk sınıfa konuldu. Düşük görüşlü dilimlerin %0,06'sında RVR eksikti ve bunlarda hâkim görüş kullanıldı.

# Yöntem

Şekil @fig:arch çalışmanın veri akışını göstermektedir.

## Problem Tanımı

Gözlem bulunan her $t$ anı için bir $f_h$ modeli, $h$ saat sonrasının sisli olma olasılığını tahmin eder:

$$ p_{h}(t)=f_{h}\left(\mathbf{x}(t)\right) $$ {#eq:prob}

Burada $\mathbf{x}(t)$, yalnızca $t$ anına kadar yayımlanmış rasatlardan hesaplanan öznitelik vektörüdür. Olasılık $\tau_{h}$ eşiğini aşarsa uyarı verilir. ILS kategorisi için Frank ve Hall'un [@frank2001] yöntemi kullanıldı. RVR'nin 550 m'nin ve 350 m'nin altına inme olasılıkları ($P_{550}$ ve $P_{350}$) ayrı iki modelle tahmin edilir, sınıf olasılıkları bunların farkından bulunur ve $P_{350}$'nin $P_{550}$'yi aşmasına izin verilmez.

![page](architecture.png){#fig:arch} Çalışmanın ve erken uyarı uygulamasının veri akışı. Uygulama çevrimdışı çalışmanın çözücüsünü, kalite kontrolünü, özniteliklerini ve modellerini kullandığından iki taraftaki tahminler aynıdır.

## Öznitelikler

Modellere 77 öznitelik verildi (Tablo @tab:feat). Bir bölümü o anki durumu anlatır: görüş, RVR, sıcaklık, çiy noktası ve ikisi arasındaki fark, bağıl nem [@alduchov1996], rüzgâr, basınç ve bulutlar. Sis, pus, kar ve yağmur gibi hava olayları ayrı göstergeler olarak eklendi. Eğilim öznitelikleri son 1, 3 ve 6 saatteki değişimi verir.

Bellek terimleri daha geriye bakar. Son 12 saatin en yüksek sıcaklığından bu yana havanın ne kadar soğuduğu, önceki 6–72 saatte sis, yağış ve karın ne sıklıkta görüldüğü ve son sisten beri geçen süre bunlardandır. Son grup takvim ve Güneş terimleridir. Güneş yüksekliği ile gün doğumuna kalan süre [@spencer1971] hem $t$ hem $t+h$ anı için hesaplandı. Güneş'in birkaç saat sonra nerede olacağı şimdiden bilindiği için bu, modele gelecekten bilgi sızdırmaz.

{{table:features|col}}{#tab:feat}

## Modeller

On üç model altı ailede toplanmaktadır. Hepsinde aynı veri, bölümleme, kalibrasyon ve eşik kuralı kullanıldı.

*Doğrusal ve analog modeller:* Lojistik regresyon (LR) [@cox1958] en basit modeldir. Analog tahmin [@hansen2007; @delle2013] arşivde şu ana en çok benzeyen $k$ durumu bulup bunların yüzde kaçında $h$ saat sonra sis olduğuna bakar. Benzerlik, Güneş yüksekliği dahil 13 değişkenin Öklid uzaklığıyla ölçüldü.

*Ağaçlar ve EBM:* Rastgele orman (RF) [@breiman2001] ile üç gradyan artırma kütüphanesi kullanıldı: XGBoost [@chen2016], LightGBM [@ke2017] ve CatBoost [@prokhorenkova2018]. Artırma modellerinin hiperparametreleri Optuna [@akiba2019] ile 30 denemede arandı. EBM her öznitelik için ayrı bir eğri, buna ek olarak en güçlü ikili etkileşimlerden 10 ya da 20 tanesini öğrenir. Tahmini bu parçaların toplamı olduğundan doğrudan okunabilir.

*Sinir ağları:* Çok katmanlı algılayıcı (MLP) diğerleriyle aynı 77 özniteliği alır. LSTM [@hochreiter1997], GRU [@cho2014], zamansal evrişim ağı (TCN) [@bai2018] ve Transformer [@vaswani2017] ise son 12 saati bir dizi olarak okur (24 adım, 22 değişken ve bir gözlem maskesi). Dizinin özeti bellek ve Güneş terimleriyle birleştirilir, ağ da üç hedef ile üç öngörü süresinden oluşan dokuz görevi birlikte öğrenir. Eğitimde pozitif sınıfı ağırlıklandırılmış çapraz entropi ve AdamW [@loshchilov2019] kullanıldı, doğrulama PR-AUC'si artmayınca eğitim durduruldu.

*Topluluk:* Son model, diğerlerinin kalibre edilmiş olasılıklarının ağırlıklı ortalamasıdır. Açgözlü seçim [@caruana2004] her adımda doğrulama başarısını en çok artıran modeli ekler ve bir model birden çok kez seçilebilir.

Kod Python ile, scikit-learn [@pedregosa2011] ve PyTorch [@paszke2019] kullanılarak yazıldı. Seçilen ayarlar Ek'tedir.

## Sınıf Dengesizliği ve Kalibrasyon

Sis gözlemlerin yalnızca %1,0'ını oluşturur, RVR'nin 350 m'nin altına indiği durumlar %0,6'dır. Böyle seyrek olaylarda sık başvurulan çözüm eğitim verisini dengelemektir [@he2009]. Bunun işe yarayıp yaramadığını LR ve LightGBM üzerinde dört seçenekle denedik: veriyi olduğu gibi bırakmak, sınıf ağırlığı vermek, SMOTE [@chawla2002] ve rastgele alt örnekleme.

Ağırlıklandırma ve örnekleme olasılıkları bozduğu için her model eğitimden sonra kalibre edildi. Kalibrasyonsuz bırakma, Platt ölçeklemesi [@platt1999] ve izotonik regresyondan [@zadrozny2002] hangisinin kullanılacağı, bir sezonu dışarıda bırakan çapraz doğrulamadaki Brier skoruna göre belirlendi [@niculescu2005]. Uyarı eşiği $\tau_{h}$, doğrulama kümesinde CSI'yı en büyük yapan değerdir.

## Eğitim, Doğrulama ve Test

Veri zaman sırasına göre bölündü (Tablo @tab:split). Modeller 2019 yazına kadar olan kayıtlarla eğitildi, ayarlar sonraki üç sezonda seçildi, sonuçlar 2022/23–2025/26 sezonlarında ölçüldü. Temmuz 2026'dan sonrası operasyonel değerlendirmeye ayrıldı. Rastgele bölme burada yanıltıcı olurdu, çünkü aynı sisin art arda gelen yarım saatleri neredeyse aynıdır ve biri eğitime, öbürü teste düştüğünde model ezberlediği olayı tahmin etmiş gibi görünür [@kaufman2012; @vorndran2022].

Hiperparametre, kalibrasyon ve eşik kararlarının hiçbirinde test sezonları kullanılmadı. Sızıntıya karşı iki de otomatik test yazdık: ilki $t$'den sonraki bütün rasatlar silindiğinde özniteliklerin değişmediğini, ikincisi hedefin $t$ anındaki gözlemi yeniden kullanmadığını denetler.

{{table:splits|col}}{#tab:split}

## Karşılaştırma Tahminleri

*Kalıcılık*, $t$ anında ne gözleniyorsa $t+h$ için de onu tahmin eder.

*Tahminci kuralı*, radyasyon sisi için elle uygulanabilecek basit bir kuraldır: çiy noktası farkı ve rüzgâr belirli değerlerin altındaysa sis beklenir. Eşikler doğrulama sezonlarında 80 bileşim arasından seçildi. En iyi çıkan kurala göre, tahmin edilen saat gece ise ve fark en çok 0,5 °C, rüzgâr en çok 3 kt ise ya da o anda zaten sis varsa sis beklenmelidir.

*Klimatoloji*, eğitim döneminde o ayın o saatinde sisin görülme sıklığıdır ve Brier beceri skorunun sıfır noktasıdır.

*TREND ve TAF* için $t$ anında yürürlükte olan son tahmin alındı. Böylece tahminci de model de aynı ana kadarki bilgiyle değerlendirilmiş olur. Bu tahminlerde değişim grupları bulunduğundan tek bir görüş değeri okumak her zaman mümkün değildir [@mahringer2008] ve bu nedenle iki okuma yapıldı. *Hâkim* okuma ana koşulları, FM gruplarını ve tamamlanmış BECMG değişimlerini alırken *en kötü* okuma süren BECMG geçişlerinin, TEMPO'nun ve PROB30/40'ın alt sınırını da hesaba katar. TREND 2 saatlik olduğundan yalnızca $h \le 2$ için kullanıldı.

## Skorlar

İsabet sayısı $a$, yanlış uyarı sayısı $b$, kaçırılan olay sayısı $c$ ve doğru ret sayısı $d$ olmak üzere kategorik skorlar şöyledir [@jolliffe2012; @wilks2019]:

$$ \mathrm{POD}=\frac{a}{a+c},\quad \mathrm{FAR}=\frac{b}{a+b},\quad \mathrm{CSI}=\frac{a}{a+b+c} $$ {#eq:pod}

$$ \mathrm{HSS}=\frac{2(ad-bc)}{(a+c)(c+d)+(a+b)(b+d)} $$ {#eq:hss}

Başlıca ölçütümüz CSI'dır, çünkü sissiz geçen on binlerce kolay dilimi hesaba katmaz. Heidke beceri skoru (HSS) ise başarıyı rastlantıya göre ölçer [@heidke1926; @doswell1990]. Olasılıklar için kesinlik–duyarlılık eğrisi altındaki alan (PR-AUC) [@saito2015; @davis2006], ROC alanı ve Brier skoru [@brier1950; @murphy1973] kullanıldı:

$$ \mathrm{BS}=\frac{1}{N}\sum_{i=1}^{N}(p_{i}-o_{i})^{2},\qquad \mathrm{BSS}=1-\frac{\mathrm{BS}}{\mathrm{BS}_{\mathrm{klim}}} $$ {#eq:bs}

ILS kategorileri sıralı olduğundan sıralı olasılık skoruyla [@epstein1969] değerlendirildi:

$$ \mathrm{RPS}=\frac{1}{K-1}\sum_{k=1}^{K}\left(F_{k}-O_{k}\right)^{2} $$ {#eq:rps}

Burada $F_{k}$ ve $O_{k}$ birikimli tahmin ve gözlem dağılımlarıdır ($K=3$). RPS'nin klimatolojiye göre beceri skoru RPSS ile gösterilir. Modellerin ortalama sırası hesaplanırken seyrek olaylar için önerilen SEDI [@ferro2011] de kullanıldı.

Bir tahminin kullanıcıya ne kazandırdığı maliyet–kayıp modeliyle ölçüldü [@richardson2000]. Önlem almanın maliyeti $C$, önlemsiz yakalanmanın kaybı $L$ ise kullanıcı, olasılık $\alpha=C/L$ değerini aştığında önlem alır. Göreli ekonomik değer $V$, klimatolojiyle yetinen kullanıcıda 0, kusursuz tahminde 1'dir.

Yarım saatlik gözlemler birbirinden bağımsız olmadığı için güven aralıkları günler bütün olarak yeniden örneklenerek hesaplandı [@kunsch1989; @wilks1997]. İki tahmin arasındaki fark aynı günler üzerinde eşleştirilerek sınandı (CSI ve HSS için 2000, PR-AUC ve BSS için 300 yineleme). On üç modelin karşılaştırmasında her model o öngörü süresinin en iyisiyle 1000 yinelemede kıyaslandı ve p değerleri Holm yöntemiyle [@holm1979] düzeltildi.

## SHAP

LightGBM modelleri TreeSHAP [@lundberg2020] ile açıklandı. Bu yöntemde modelin log-odds çıktısı, özniteliklerin katkılarının toplamı olarak yazılır [@lundberg2017]:

$$ g(\mathbf{x})=\phi_{0}+\sum_{j=1}^{M}\phi_{j} $$ {#eq:shap}

$\phi_{0}$ ortalama çıktı, $\phi_{j}$ ise $j$ özniteliğinin Shapley değeridir [@shapley1953]. Genel önem, test sezonlarındaki bütün sis durumları ile rastgele seçilen 6000 sissiz durum üzerinden hesaplandı.

## Erken Uyarı Uygulaması

LightGBM modelleri bir web uygulamasıyla kullanıma açıldı (Şekil @fig:app). Uygulama son 7 günün METAR'larını NOAA'dan, ona erişemezse IEM'den indirir, ardından çevrimdışı çalışmayla aynı kodu çalıştırarak 1–6 saat için sis olasılığını, 1, 3 ve 6 saat için ILS kategorisini ve tahmini en çok etkileyen etkenleri yayımlar. Sis varsa ya da 1–2 saatlik olasılık eşiği aşıyorsa uyarı kırmızıdır. Yalnızca 3–6 saatlik tahmin eşiği aşıyorsa turuncu, herhangi bir olasılık eşiğin yarısını aşıyorsa sarı (izleme) olur.

![col](app_screenshot.png){#fig:app} Erken uyarı uygulaması. Solda durum özeti, gözlenen görüşe göre çizilen pist sahnesi ve önümüzdeki 6 saatin olasılıkları, sağda seçilen saati etkileyen etkenler ve ILS kategorisi vardır.

Herkese açık kopya GitHub Actions üzerinde yarım saatte bir çalışır ve https://atasakik.github.io/esenboga-fog-nowcasting/ adresinde yayımlanır. İlk gün zamanlama sorun çıkardı: GitHub'ın kendi zamanlayıcısı on bir saatte yalnızca iki kez çalışınca çalıştırmaları dış bir zamanlayıcıya bağladık. Rutin rasatlar da veri servisine gözlemden 8–17 dakika sonra düştüğünden çalıştırmalar her saatin 10. ve 40. dakikasına alındı. Yine de atlanan bir an olursa sonraki çalıştırma onu, yalnızca o ana kadarki rasatları kullanarak sonradan hesaplar; bu tahminler ayrı işaretlenir ve gerçek zamanlı skorlara katılmaz.

# Bulgular

## Genel Başarım

Test sezonlarında 70 037 tahmin anı ve 446 sis dilimi vardır. Topluluk da LightGBM de 1 saat önceden bu dilimlerin 368'ini bildi ve 59 kez boşuna uyardı. Kalıcılık ise 352 dilimi yakalarken 94 yanlış uyarı verdi. CSI olarak fark 0,729'a karşı 0,652'dir (Tablo @tab:main).

Süre uzadıkça kalıcılık modellerden çok daha hızlı zayıflamaktadır (Şekil @fig:lead). 3 saatte en iyi CSI 0,472 (LSTM), kalıcılıkta 0,321'dir. 6 saatte topluluk 240, kalıcılık 102 dilimi yakalamış, CSI'lar 0,341 ve 0,129 olmuştur. Buna karşılık topluluğun 6 saatlik uyarılarının yarısından biraz fazlası boşa çıkmıştır (FAR 0,517). LightGBM'in kalıcılığa göre CSI kazancı 1 saatte %12, 3 saatte %45, 6 saatte %130'dur.

![col](leadtime.png){#fig:lead} Test sezonlarında LightGBM ve kalıcılığın öngörü süresine göre CSI ve HSS değerleri, 1 saatte METAR TREND. Gölgeli alan 1, 3 ve 6 saatte hesaplanan %95 bootstrap aralığıdır, aradaki değerler enterpole edilmiştir.

ROC alanı bütün modellerde 0,96'nın üzerindedir. Çok sayıdaki kolay sissiz dilimi de saydığı için bu değer aldatıcıdır ve Şekil @fig:pr'deki kesinlik–duyarlılık eğrileri daha açıklayıcıdır. 1 saatte, analog tahmin dışında, eğriler neredeyse üst üste binerken 6 saatte LSTM ile topluluk diğerlerinden belirgin biçimde ayrılır. Brier beceri skoru da benzer bir sonuç verir. Kalıcılık 3 ve 6 saatte klimatolojiden bile kötüyken modellerin hepsi 6 saatte artıdadır (analog tahminde 0,13, diğerlerinde 0,25–0,32).

{{table:main_results|page}}{#tab:main}

![page](pr_curves.png){#fig:pr} Test sezonlarında her ailenin en iyi modeline ait kesinlik–duyarlılık eğrileri (parantez içinde PR-AUC). İşaretler olasılık vermeyen karşılaştırma tahminlerini gösterir.

Farkların güvenilir olup olmadığına gün-blok bootstrap ile bakıldı (Tablo @tab:ci). Topluluğun CSI'da kalıcılığa üstünlüğü 1 saatte 0,077 [0,054; 0,103], 3 saatte 0,136 [0,099; 0,173], 6 saatte 0,213 [0,143; 0,282] çıktı. On üç modelin on ikisi üç sürede de kalıcılıktan anlamlı biçimde iyidir. Tek istisna 1 saatlik analog tahmindir: 0,019 [−0,003; 0,041]. Sonuç tek bir yıla da bağlı değildir (Tablo @tab:season). Bütün modeller her sezonda kalıcılığı geçmiş, yalnızca analog tahmin 2025/26'da 1 saatlik tahminde az farkla geride kalmıştır.

{{table:bootstrap_ci|col}}{#tab:ci}

{{table:per_season|col}}{#tab:season}

## On Üç Modelin Karşılaştırılması

Her öngörü süresinde birinci olan bir model yoktur (Tablo @tab:bench). 1 saatte topluluk, ağaç modelleri ve EBM öndedir, EBM'nin CSI'sı (0,728) en iyi değerin yalnızca 0,001 gerisindedir. Topluluğun PR-AUC'si bütün sinir ağlarından, CatBoost'tan, LR'den ve analog tahminden anlamlı ölçüde yüksektir (Holm düzeltmeli p < 0,05). Rastgele orman, XGBoost, LightGBM ve EBM ile arasındaki fark ise anlamlı değildir.

3 ve 6 saatte en yüksek PR-AUC GRU'nun (0,685 ve 0,517), 3 saatte en yüksek CSI LSTM'indir. Ancak dört sezonluk veri bu üstünlüğü kanıtlamaya yetmemektedir. Bu iki sürede GRU'dan anlamlı ölçüde kötü olanlar analog tahmin ile, yalnızca 3 saatte, MLP ve Transformer'dır. Beş skor ve üç öngörü süresi üzerinden ortalama sırada topluluk birinci (2,3), LightGBM ikinci (3,9), LSTM üçüncüdür (4,5). LR on birinci sırada kalmasına rağmen kalıcılığı, TREND'i ve tahminci kuralını her sürede geçmiştir.

{{table:benchmark|page}}{#tab:bench}

Topluluğun üyeleri öngörü süresine göre değişmiştir. 1 saatte XGBoost, LSTM, CatBoost ve GRU, 6 saatte GRU, XGBoost, Transformer ve CatBoost seçilmiş, 3 saatte dört aileden yedi üye girmiştir. Farklı türden modeller farklı yerde yanıldığı için ortalamaları tek bir modelden daha tutarlı olmaktadır.

Tahminci kuralı 1 saatte 446 dilimin 380'ini yakaladı (POD 0,85), ama bunun için 556 kez boşuna uyardı. CSI'sı 1 ve 3 saatte kalıcılığın da altında kalmış (0,38 ve 0,27), 6 saatte ise 0,15 ile kalıcılığı az farkla geçmiştir.

Şekil @fig:value bu skorların kullanıcı için ne anlama geldiğini göstermektedir. Önlem almanın ucuz olduğu bir kullanıcıda ($\alpha$ = 0,05) topluluğun değeri 1, 3 ve 6 saatte 0,89, 0,77 ve 0,70'tir. Kalıcılıkta bu değerler 0,78, 0,46 ve 0,19, 1 saatlik TREND'de 0,74'tür. $\alpha$ = 0,2 olduğunda topluluk 0,81, 0,55 ve 0,39'da kalırken kalıcılık 3 saatte 0,36'ya, 6 saatte 0,04'e iner. Olasılık veren bir modelde her kullanıcı kendi eşiğini seçebilir, evet–hayır diyen bir tahminde bu olanak yoktur.

![page](economic_value.png){#fig:value} Her ailenin en iyi modelinin ve karşılaştırma tahminlerinin göreli ekonomik değeri. Yatay eksen kullanıcının maliyet–kayıp oranıdır. Olasılık veren tahminlerde $p \ge \alpha$ ise önlem alındığı varsayılır.

Eğitim süreleri kısadır: LightGBM 3, LR 5, EBM 275 saniyede eğitilmiştir (Tablo @tab:cost). Seçimde asıl fark açıklanabilirliktedir. LR ve EBM kendi tahminini doğrudan açıklar, ağaç modelleri TreeSHAP ile tam olarak açıklanabilir, sinir ağları ve topluluk için ise yaklaşık yöntemler gerekir. 1 saatlik tahminde okunabilir bir model olan EBM'yi seçmek neredeyse hiçbir şey kaybettirmez. Süre uzadıkça bunun bedeli artar: GRU, PR-AUC'de EBM'nin 3 saatte 0,05, 6 saatte 0,08 önündedir.

{{table:cost|col}}{#tab:cost}

## TREND ile Karşılaştırma

METAR'ın sonundaki TREND, 1 saatlik tahminde kalıcılığı geçememiştir. Hâkim okumanın CSI'sı 0,623, en kötü okumanınki 0,622, kalıcılığınki 0,652'dir (Tablo @tab:trend). LightGBM ile TREND arasındaki fark CSI'da 0,106 [0,073; 0,138], HSS'de 0,076 [0,052; 0,103] olup ikisi de anlamlıdır.

Bunun nedeni havanın değiştiği anlara bakıldığında görülür. Test sezonlarında 94 dilimde sis yokken bir saat sonra sis vardır, 94 dilimde de var olan sis bir saat içinde kalkmıştır (bir olay art arda iki dilimde sayılabilir). TREND'in hâkim okuması oluşan sislerin hiçbirini bildirmemiş, en kötü okuma 9'unu bildirmiştir. Dağılan sislerin ise 10'unu görmüştür. LightGBM aynı dilimlerde 22 oluşumu ve 46 dağılmayı bildi. Kalıcılık tanımı gereği ikisini de bilemez. Yani 1 saatte CSI farkının küçük görünmesi, dilimlerin çoğunda havanın zaten değişmemesindendir.

{{table:trend|col}}{#tab:trend}

## Sisin Başlangıcı ve Dağılması

En az 2 saat sissiz geçtikten sonra oluşan sis başlangıç sayıldığında test sezonlarında 48 başlangıç ve 44 dağılma kalmaktadır (Şekil @fig:onset). Dağılmayı modeller iyi görmektedir. 1 saatte EBM dağılmaların %41'ini, LightGBM %34'ünü bildi. 6 saatte LSTM ve EBM %77'ye ulaştı, ama olayların çoğu altı saatten kısa sürdüğü için bu sürede kalıcılık da %68'i bulmaktadır.

Başlangıç ise bu çalışmanın en zayıf noktasıdır. Uyarı eşiğinde şekildeki modellerin en iyi sonucu, topluluğun 6 saat önceden 48 başlangıçtan 11'ini (%23) bilmesidir. Eşiği yarıya indiren izleme seviyesi biraz yardımcı olur: LightGBM 1, 3 ve 6 saat önceden başlangıçların %25, %21 ve %38'ini işaretler. Karşılığında CSI 0,729'dan 0,692'ye, 0,467'den 0,435'e ve 0,297'den 0,271'e düşer.

![col](onset_dissipation.png){#fig:onset} Uyarı eşiğinde, test sezonlarındaki sis başlangıçlarının (solda) ve dağılmalarının (sağda) doğru tahmin edilme oranı.

## ILS Kategorisi

Sıralı RVR tahmininde bütün modeller klimatolojiden iyidir (Tablo @tab:rvr). Topluluğun RPSS'si 1, 3 ve 6 saatte 0,642, 0,433 ve 0,284 iken kalıcılık 0,427'den −0,166'ya ve −0,695'e iner. CAT III koşullarında (RVR < 350 m) en iyi CSI 1 saatte LightGBM'de (0,578), 3 saatte topluluktadır (0,381). Kalıcılıkta aynı değerler 0,521 ve 0,225'tir.

Hatalar en çok ortadaki sınıfta toplanmıştır. LightGBM 1 saat önceden 302 CAT III diliminin 229'unu (%76) doğru sınıfa koyarken 152 CAT II diliminin yalnızca 45'ini doğru bildi. 350–550 m dar bir geçiş aralığı olduğundan bu beklenen bir sonuçtur.

{{table:rvr|col}}{#tab:rvr}

## Dengesizlik ve Kalibrasyon

Veriyi dengelemek beklenen kazancı getirmemiştir (Tablo @tab:imb). LR'de doğrulama PR-AUC'si 0,759'dan 0,720–0,747'ye düşmüş, LightGBM'de görülen küçük kazançlar test sezonlarında tutarlı olmamıştır. Ham olasılıklar ise ciddi biçimde bozulmuştur: sınıf ağırlığı LR'nin Brier skorunu 0,0026'dan 0,0261'e, yani on katına çıkarmıştır. Kalibrasyon bu bozulmanın çoğunu giderir. Veriye hiç dokunmadan eğitip sonra kalibre etmek öbür yollar kadar iyi sonuç verdiğinden bütün modellerde bu yol seçildi.

{{table:imbalance|col}}{#tab:imb}

![col](reliability.png){#fig:rel} Topluluk (düz çizgi) ve LightGBM (kesikli çizgi) tahminlerinin güvenilirlik diyagramı, test sezonları. 15'ten az tahmin içeren aralıklar gösterilmemiştir.

Kalibre edilmiş olasılıklar gerçekleşen sıklıklara yakındır (Şekil @fig:rel). Test sezonlarında sis, eğitim dönemindekinin yarısı kadar sık görüldüğü için (%0,64'e karşı %1,24) bu kendiliğinden beklenecek bir sonuç değildi. Kalibrasyonun yapıldığı doğrulama sezonlarında sıklığın testtekine yakın olması (%0,59) burada işe yaramıştır.

## Açıklanabilirlik

Model 1 saat sonrasını tahmin ederken en çok o ana bakmaktadır. Bağıl nem, görüş ve çiy noktası farkının içinde bulunduğu anlık durum grubu toplam SHAP katkısının %78'ini alır (Şekil @fig:groups). 6 saatte bu pay %41'e inerken takvim ve Güneş terimleri %6'dan %28'e, bellek terimleri %6'dan %21'e çıkar.

![col](shap_groups.png){#fig:groups} Toplam ortalama mutlak SHAP değerinin öznitelik gruplarına dağılımı.

6 saatlik modelde en etkili öznitelikler son 6 saatin en yüksek bağıl nemi, şimdiki bağıl nem, çiy noktası farkı ve sıcaklıktır (Şekil @fig:bee). Nemli hava, düşük sıcaklık ve uzun gece tahmini sise doğru iter. Tahmin edilen saat gün doğumundan sonraysa olasılık düşer.

![col](shap_beeswarm_6h.png){#fig:bee} 6 saatlik modelde en önemli on iki özniteliğin SHAP değerleri. Renk, öznitelik değerinin yüzdelik sırasıdır.

Bağımlılık grafikleri (Şekil @fig:dep) radyasyon sisinin bilinen koşullarıyla uyumludur [@gultepe2007]. Çiy noktası farkı 2 °C ve altındayken log-odds 1,4'e kadar artmakta, 4 °C'yi geçince azalmaktadır. 3 kt ve altındaki rüzgâr sisi destekler, 4–10 kt arasındaki rüzgâr ise havayı karıştırarak sisi bastırır. Son 6 saatte bağıl nem %93'ü aşmışsa olasılık belirgin biçimde yükselir. Güneş ufkun yaklaşık 15° üzerine çıktığında katkı eksiye döner.

![page](shap_dependence.png){#fig:dep} 3 saatlik modelde çiy noktası farkı, rüzgâr hızı, tahmin edilen saatteki Güneş yüksekliği ve son 6 saatin en yüksek bağıl nemi için SHAP bağımlılığı. Renk, etkileşen değişkeni gösterir.

## Örnek Olay: 17–18 Aralık 2022

Bu olayda sis iki kez oluşmuştur (Şekil @fig:case). İlki 17 Aralık'ta yaklaşık 10 UTC'ye kadar sürdü. Hava öğleden sonra açıldı, sis 16:50 UTC'de yeniden geldi ve 18 Aralık 03:50 UTC'ye kadar kaldı. Bu sırada RVR çoğunlukla 200–400 m arasındaydı.

Yeniden oluşmadan yarım saat önce, 16:20 UTC'de görüş 1200 m iken 3 saatlik model 0,82 olasılıkla sis bekliyordu (eşik 0,33). SHAP bu tahminin nereden geldiğini gösterir (Şekil @fig:local): düşen minimum görüş +1,74, 650 m'lik RVR +0,96, 1 °C'lik çiy noktası farkı ve %93'lük bağıl nem +0,88'er katkı yapmıştır. Buna karşılık sisin 16:50'de geleceğini 3 ya da 6 saat önceden gören bir tahmin yoktur. Sis oluştuktan sonra 3 ve 6 saatlik tahminler onun gece boyunca süreceğini doğru bildi, sabahki dağılmada ise geç kaldı.

![page](case_study.png){#fig:case} 17–18 Aralık 2022'de LTAC'de gözlenen görüş ve RVR ile her geçerlilik saatinden 1, 3 ve 6 saat önce verilen LightGBM sis olasılıkları.

![col](shap_waterfall.png){#fig:local} 17 Aralık 2022 16:20 UTC'de verilen 3 saatlik tahminin SHAP açıklaması (görüş 1200 m, sis 30 dakika sonra oluştu).

## Gerçek Zamanlı Sonuçlar

Canlı sistem iki yoldan denetlendi. Temmuz–Ekim 2026 arşivi web uygulamasının koduyla yeniden oynatıldığında her öngörü süresinde 5 727–5 737 tahmin üretildi; bu dönemde sis olmadı, sistem de hiç uyarı vermedi. Ardından 40 rastgele anda öznitelikler canlı sistemin yaptığı gibi baştan hesaplandı ve toplu hesapla aradaki en büyük fark 240 karşılaştırmada 0,0 çıktı.

Buradaki gerçek zamanlı kayıt 29 Ekim 2026'da başlar ve 15 Aralık 2026 00 UTC'de dondurulmuştur (46,3 gün). 2 224 tahmin anının 2 167'si zamanında, 54'ü sonradan hesaplandı, 3'ü kayboldu. GitHub Actions'ta 2 162 çalıştırma başarılı oldu, 5'i platform hatası yüzünden yarıda kaldı.

Bu dönemde 39 yarım saatlik gözlemde görüş 1000 m'nin altına indi. Bunlar beş olaya karşılık gelir (Tablo @tab:episodes, Şekil @fig:live): dördü sis, biri kardır. Sislerin üçünde RVR 225–275 m'ye düşmüş, yani CAT III gerekmiştir.

{{table:live_episodes|col}}{#tab:episodes}

Tablo @tab:live gerçek zamanlı 12 985 tahminin sonucunu vermektedir. 2 saatten itibaren LightGBM kalıcılıktan yüksek CSI almıştır: 3 saatte 0,34'e karşı 0,26, 6 saatte 0,16'ya karşı 0,05. Ancak beş olayla bu farkların hiçbiri istatistiksel olarak anlamlı değildir. Anlamlı olan tek fark, 2 saatte TREND'e karşı olandır (0,24 [0,01; 0,50]). TREND bu sürede 39 gözlemin yalnızca 9'unu yakalamıştır.

1 saatte ise model geride kaldı: LightGBM 0,47, TREND 0,54, kalıcılık 0,56. Farkın çoğu 11 Aralık'taki kar yağışından gelir (4 numaralı olay). Kar, görüşü 4 saat boyunca 700–900 m'ye indirdi. Radyasyon sisini öğrenmiş olan modelin olasılığı bu sırada 0,23'ün altında kaldı ve sekiz gözlemin hepsi kaçırıldı, kalıcılık ise altısını yakaladı. Bu olay ve çevresindeki 2 saat çıkarıldığında 1 saatlik CSI modelde 0,56, kalıcılıkta 0,55 olmakta, diğer sürelerde ise model önde kalmaktadır (2 saatte 0,50'ye karşı 0,38, 3 saatte 0,39'a karşı 0,29, 6 saatte 0,17'ye karşı 0,07).

{{table:live|col}}{#tab:live}

Beş olayın üçünde başlangıçtan önce uyarı verildi, bunların en erkeni 6 saat önceydi. İzleme seviyesi dört olayı işaretledi. En uzun CAT III sisi (2 numaralı olay) ise habersiz geldi: görüş 30 dakikada 2500 m'den 400 m'ye inmişti ve elde yalnızca 5 saat önceki bir izleme işareti vardı. Test sezonlarında görülen zayıflık böylece canlı kayıtta da ortaya çıktı. Buna karşılık sis bir kez oluştuktan sonra model onu iyi izledi: 2 ve 5 numaralı olayların 24 gözleminden 23'ünü 1 saat önceden bildi. Skorlar yine de test sezonlarındakinden düşüktür (LightGBM 1, 3 ve 6 saatte 0,47, 0,34 ve 0,16, testte 0,73, 0,47 ve 0,30).

![page](live_season.png){#fig:live} Gerçek zamanlı kayıt, 29 Ekim–14 Aralık 2026 (UTC). (a) Gözlenen görüş, raporlandığında RVR (noktalar) ve numaralı beş olay. Kesikli çizgi 1000 m'dir. (b), (c) 2 numaralı olay ile 4 ve 5 numaralı olaylar: üstte görüş ve RVR, altta her saat için 1, 3 ve 6 saat önce yayımlanan olasılıklar. Dolu işaretler uyarıları (p ≥ τ), gri alanlar 1000 m'nin altındaki görüşü gösterir.

TAF ile iki 30 günlük pencerede karşılaştırma yapılabildi. İlkinde (29 Eylül–30 Ekim 2026, öngörü süresi başına yaklaşık 1 420 tahmin) sis olmadı, ne TAF ne model sis bekledi. İkinci pencere (15 Kasım–14 Aralık) 17 düşük görüş gözlemi içerir (Tablo @tab:taf). Burada TAF'ın en kötü okuması başarılıdır. 1 saatte 17 gözlemin hepsini yakalamış, ancak uyarılarının %55'i boşa çıkmıştır (CSI 0,45). 3 ve 6 saatte de en yüksek CSI onundur (0,30 ve 0,18). 1 saatte en yüksek değer yine kalıcılıktadır (0,55). LightGBM 1, 3 ve 6 saatte 0,33, 0,23 ve 0,04'te kalmış, TAF'ın hâkim okuması ise yalnızca iki gözlemi bilmiştir (1 saatte CSI 0,09).

Bu gözlemlerin yaklaşık yarısı kar olayına aittir. Tahminciler karı neredeyse bir gün önceden, 10 Aralık 10:40 UTC'deki TAF'tan başlayarak duyurmuştu (kar içinde TEMPO 500–1200 m). Sayısal hava tahmini kullanmayan bir model bunu göremez. 12 Aralık sisi için de 11 Aralık 10:40 UTC'den itibaren %40 olasılıkla 500 m verilmişti.

{{table:taf|col}}{#tab:taf}

# Tartışma

Girişteki üç soruya dönelim. Yalnızca havalimanının kendi rasatlarıyla sis 1 saat önceden iyi, 3 saat önceden orta, 6 saat önceden ise zayıf ama kalıcılıktan çok daha iyi tahmin edilebilmektedir. Zor olan sisin sürmesi değil, başlamasıdır. Tek bir noktadaki METAR çevreden gelen nemi ya da yerden birkaç yüz metre yukarıdaki inversiyonu göstermediği için sayısal model, uydu veya tavan ölçer verisi en çok başlangıç tahmininde işe yarayacaktır [@herman2016; @kamangir2021].

İkinci sorunun yanıtı hangi resmî tahminden söz edildiğine bağlıdır. TREND 1 saatte kalıcılıktan neredeyse farksız davranmakta, sisin oluşacağını hemen hiç, dağılacağını da seyrek söylemektedir. Basit bir istatistiksel destek bile burada tahminciye bir şey katabilir. TAF'ta durum farklıdır, çünkü tahminci sayısal modellere de baktığından kar gibi büyük ölçekli bir olayı neredeyse bir gün önceden görebilmiştir. Süre uzadıkça rasatların yerini sayısal tahminin aldığını Dietz vd. [@dietz2019b] Viyana'da da göstermişti. Modelimiz bu nedenle TAF'ın yanında, önümüzdeki birkaç saatin zamanlaması için kullanılmalıdır.

Model seçimi ise görece az fark ettirmiştir. Herhangi bir modelle kalıcılık arasındaki fark, iyi modellerin kendi aralarındaki farktan çok daha büyüktür. 1 saatte ağaç modellerinin önde olması, tablo biçimli veriler hakkında bilinenlerle uyumludur [@grinsztajn2022]. 3–6 saatte yinelemeli ağların öne geçmesi, son 12 saatin gidişinin bu sürelerde daha çok bilgi taşımasıyla açıklanabilir. En tutarlı sonucu topluluk vermiştir, ama bunun için on iki modelin eğitilmesi gerekir. Web uygulamasında LightGBM'in kullanılmasının nedeni budur: genel sıralamada ikincidir, saniyeler içinde eğitilir ve her tahmini tam olarak açıklanabilir.

Sonuçlarımız Esenboğa'daki önceki çalışmalarla doğrudan karşılaştırılamaz. Bunların ikisi görüşün kendisini hesaplamış, üçüncüsü öngörü süresi belirtmeden sisi sınıflandırmıştır. Yine de ortak bir nokta vardır. Oğuz ve Pekin'in [@oguz2019] ağı, görmediği yıllarda belirgin biçimde kötüleşmişti. Bizim gerçek zamanlı skorlarımız da test skorlarının altında kaldı. Eğitimle aynı yıllardan ayrılan bir test kümesi böyle bir kaybı göstermez.

Çalışmanın sınırlarına gelince, tek havalimanı incelenmiş, modellerin başka meydanlara taşınıp taşınamayacağı denenmemiştir [@cerda2025]. TAF karşılaştırması iki aylık veriye dayanır ve bunun yalnızca bir ayında düşük görüş vardır. Gerçek zamanlı kayıtta beş olay bulunmaktadır. Hedefimiz nedenine bakmadan her düşük görüşü saydığı hâlde modeller çoğunlukla radyasyon sisini öğrenmiştir; kara özgü ek öznitelikler, belki de ayrı bir hedef gerekir. Dört test sezonu birbirine yakın modelleri sıralamak için azdır, 250 000 eğitim örneğini örnekleme yapmadan kullanamayan tablo temel modelleri [@hollmann2025] de denenmemiştir. Son olarak, sis 21 yılda azaldığı için modellerin zaman zaman yeniden eğitilmesi gerekecektir.

# Sonuç

Bu makalede Esenboğa Havalimanı için sis ve düşük görüş, 21,8 yıllık METAR/SPECI rasadı kullanılarak 1, 3 ve 6 saat önceden tahmin edildi. On üç modelin hepsi dört test sezonunun toplamında kalıcılıktan yüksek skor aldı ve bu fark, 1 saatlik analog tahmin dışında istatistiksel olarak anlamlı çıktı. Genel sıralamada topluluk birinci, LightGBM ikinci oldu. LightGBM 1 saatte resmî TREND tahminini de 0,106 CSI farkıyla geçti.

Gerçek zamanlı çalışmanın ilk 46 gününde sistem tahmin anlarının %99,9'unu kapsadı ve beş olayın üçünde önceden uyardı. 2 saatten itibaren kalıcılıktan iyi sonuç aldı, fakat bu üstünlüğün anlamlı olup olmadığını söylemek için daha çok olay gerekmektedir. Kaçırdığı kar yağışı ve habersiz gelen sis, bundan sonra ne yapılacağını da belirlemiştir. Modele sayısal hava tahmini eklenecek, kar ayrı ele alınacak ve kayıt sezon sonuna kadar sürdürülerek TAF ile yeniden karşılaştırılacaktır.

# Ek {-}

Seçilen hiperparametreler Tablo @tab:hp'dedir. Veri seti, çözücü, eğitim ve değerlendirme betikleri, eğitilmiş modeller, Türkçe ve İngilizce şekiller ile web uygulaması https://github.com/AtaSakik/esenboga-fog-nowcasting adresinde bulunur.

{{table:hyperparams|col}}{#tab:hp}

# Teşekkür {-}

Arşivlerini herkese açan Iowa Environmental Mesonet, Ogimet ve NOAA Aviation Weather Center'a, proje boyunca verdiği destek için YMH453 Makine Öğrenmesi dersinin öğretim üyesine teşekkür ederim.

# Kaynaklar {-}
