"""Katman kataloğu: kimlik, görünen ad, OSM etiket kuralı, çizim türü. Kural: anahtar -> değer kümesi (None = her değer); kurallardan biri yeterli.
Güvenlik açısından hassas olabilecek askerî alan, cezaevi ve kamera katmanları bilerek alınmadı."""
K = [
 ("okul","Okullar",{"amenity":{"school"}}),("anaokulu","Anaokulları ve Kreşler",{"amenity":{"kindergarten","childcare"}}),
 ("universite","Üniversiteler ve Yüksekokullar",{"amenity":{"university","college"}}),("hastane","Hastaneler",{"amenity":{"hospital"}}),
 ("saglik_merkezi","Aile Sağlığı Merkezleri ve Klinikler",{"amenity":{"clinic","doctors"}}),("eczane","Eczaneler",{"amenity":{"pharmacy"}}),
 ("dis_hekimi","Diş Hekimleri",{"amenity":{"dentist"}}),("veteriner","Veteriner Klinikleri",{"amenity":{"veterinary"}}),
 ("toplanma","Afet Toplanma Alanları",{"emergency":{"assembly_point"}}),("itfaiye","İtfaiye İstasyonları",{"amenity":{"fire_station"}}),
 ("polis","Polis ve Jandarma Karakolları",{"amenity":{"police"}}),("belediye","Belediye ve Hükümet Binaları",{"amenity":{"townhall"},"office":{"government"}}),
 ("adliye","Adliyeler",{"amenity":{"courthouse"}}),("noter","Noterler",{"office":{"notary"}}),("postane","Postaneler",{"amenity":{"post_office"}}),
 ("banka","Banka Şubeleri",{"amenity":{"bank"}}),("atm","Bankamatikler (ATM)",{"amenity":{"atm"}}),("kutuphane","Kütüphaneler",{"amenity":{"library"}}),
 ("muze","Müzeler",{"tourism":{"museum"}}),("tarihi","Tarihî Yapılar ve Anıtlar",{"historic":None}),("sinema_tiyatro","Sinema ve Tiyatrolar",{"amenity":{"cinema","theatre"}}),
 ("kultur","Kültür ve Toplum Merkezleri",{"amenity":{"community_centre","arts_centre"}}),("dugun","Düğün Salonları",{"amenity":{"events_venue"}}),
 ("cami","Camiler",{"amenity":{"place_of_worship"}}),("mezarlik","Mezarlıklar",{"landuse":{"cemetery"},"amenity":{"grave_yard"}}),
 ("park","Parklar ve Bahçeler",{"leisure":{"park","garden"}}),("oyun","Çocuk Oyun Alanları",{"leisure":{"playground"}}),
 ("spor","Spor Tesisleri ve Sahalar",{"leisure":{"sports_centre","pitch","stadium","fitness_centre","fitness_station","swimming_pool"}}),
 ("piknik","Piknik Alanları",{"tourism":{"picnic_site"},"leisure":{"picnic_table"}}),("kamp","Kamp Alanları",{"tourism":{"camp_site","caravan_site"}}),
 ("manzara","Manzara Seyir Noktaları",{"tourism":{"viewpoint"}}),("plaj","Plajlar",{"natural":{"beach"},"leisure":{"beach_resort"}}),
 ("otel","Oteller ve Konaklama",{"tourism":{"hotel","motel","guest_house","hostel","apartment","chalet"}}),
 ("restoran","Restoranlar ve Lokantalar",{"amenity":{"restaurant","fast_food","food_court"}}),("kafe","Kafeler ve Pastaneler",{"amenity":{"cafe"},"shop":{"pastry","coffee","confectionery"}}),
 ("firin","Fırınlar",{"shop":{"bakery"}}),("market","Marketler ve Bakkallar",{"shop":{"supermarket","convenience","greengrocer","butcher"}}),
 ("avm","Alışveriş Merkezleri",{"shop":{"mall","department_store"}}),("pazar","Semt Pazarları",{"amenity":{"marketplace"}}),
 ("kuafor","Kuaför ve Berberler",{"shop":{"hairdresser","beauty"}}),("oto_servis","Oto Servis ve Lastikçiler",{"shop":{"car_repair","tyres","car_parts"}}),
 ("cesme","Çeşmeler ve İçme Suyu Noktaları",{"amenity":{"drinking_water","fountain","water_point"},"man_made":{"water_tap"}}),
 ("tuvalet","Umumi Tuvaletler",{"amenity":{"toilets"}}),("geri_donusum","Geri Dönüşüm Noktaları",{"amenity":{"recycling"}}),
 ("cop","Çöp Kutuları ve Konteynerler",{"amenity":{"waste_basket","waste_disposal"}}),
 ("otopark","Otoparklar",{"amenity":{"parking"}}),("akaryakit","Akaryakıt İstasyonları",{"amenity":{"fuel"}}),
 ("sarj","Elektrikli Araç Şarj İstasyonları",{"amenity":{"charging_station"}}),("otobus_duragi","Otobüs Durakları",{"highway":{"bus_stop"}}),
 ("otogar","Otogarlar ve Terminaller",{"amenity":{"bus_station"}}),("tren_istasyonu","Tren İstasyonları",{"railway":{"station","halt"}}),
 ("demiryolu","Demiryolu Hatları",{"railway":{"rail","light_rail"}}),("taksi","Taksi Durakları",{"amenity":{"taxi"}}),
 ("bisiklet_yolu","Bisiklet Yolları",{"highway":{"cycleway"}}),("yaya_yolu","Yaya Yolları ve Kaldırımlar",{"highway":{"pedestrian","footway"}}),
 ("yaya_gecidi","Yaya Geçitleri",{"highway":{"crossing"}}),("trafik_isigi","Trafik Işıkları",{"highway":{"traffic_signals"}}),
 ("otoyol","Otoyollar ve Ana Yollar",{"highway":{"motorway","trunk","primary","motorway_link","trunk_link","primary_link"}}),
 ("kopru","Köprüler ve Viyadükler",{"bridge":None}),("tunel","Tüneller",{"tunnel":{"yes"}}),
 ("akarsu","Akarsular ve Dereler",{"waterway":{"river","stream","canal"}}),("gol","Göller ve Su Yüzeyleri",{"natural":{"water"},"landuse":{"reservoir"}}),
 ("sulak","Sulak Alanlar",{"natural":{"wetland"}}),("selale","Şelaleler",{"waterway":{"waterfall"}}),
 ("orman","Orman Alanları",{"landuse":{"forest"},"natural":{"wood"}}),("tarim","Tarım Arazileri ve Bahçeler",{"landuse":{"farmland","orchard","vineyard","greenhouse_horticulture"}}),
 ("sanayi","Sanayi Alanları",{"landuse":{"industrial"}}),("konut","Konut Alanları",{"landuse":{"residential"}}),
 ("maden","Maden ve Taş Ocakları",{"landuse":{"quarry"}}),("enerji_hatti","Yüksek Gerilim Elektrik Hatları",{"power":{"line"}}),
 ("trafo","Elektrik Trafo Merkezleri",{"power":{"substation"}}),("su_deposu","Su Depoları",{"man_made":{"water_tower","reservoir_covered"}}),
 ("havalimani","Havalimanları",{"aeroway":{"aerodrome"}}),("iskele","Vapur ve Feribot İskeleleri",{"amenity":{"ferry_terminal"}}),
 ("metro","Metro ve Tramvay İstasyonları",{"station":{"subway","light_rail"},"railway":{"tram_stop"}}),("teleferik","Teleferik ve Telesiyej Hatları",{"aerialway":{"cable_car","gondola","chair_lift"}}),
 ("kaplica","Kaplıcalar ve Hamamlar",{"natural":{"hot_spring"},"amenity":{"public_bath"}}),("magara","Mağaralar",{"natural":{"cave_entrance"}}),("golf","Golf Sahaları",{"leisure":{"golf_course"}}),
 ("ruzgar","Rüzgâr Türbinleri",{"generator:source":{"wind"}}),("gunes","Güneş Enerjisi Santralleri",{"plant:source":{"solar"}}),("baz","Telsiz ve Baz İstasyonu Direkleri",{"man_made":{"mast","communications_tower"},"tower:type":{"communication"}}),
 ("hidrant","Yangın Muslukları (Hidrant)",{"emergency":{"fire_hydrant"}}),("sokak_lambasi","Sokak Lambaları",{"highway":{"street_lamp"}}),("konsolosluk","Büyükelçilik ve Konsolosluklar",{"office":{"diplomatic"},"amenity":{"embassy"}}),
 ("barinak","Hayvan Barınakları",{"amenity":{"animal_shelter"}}),("baraj","Barajlar",{"waterway":{"dam"}}),("zirve","Dağ Zirveleri",{"natural":{"peak"}}),("aritma","Su ve Atık Su Arıtma Tesisleri",{"man_made":{"wastewater_plant","water_works"}}),
 ("fener","Deniz Fenerleri",{"man_made":{"lighthouse"}}),("marina","Yat Limanları",{"leisure":{"marina"}}),("hayvanat","Hayvanat Bahçeleri ve Akvaryumlar",{"tourism":{"zoo","aquarium"}}),
 ("lunapark","Lunapark ve Su Parkları",{"tourism":{"theme_park"},"leisure":{"water_park"}}),("kayak","Kayak Pistleri",{"piste:type":{"downhill","nordic"}}),("kilise","Kilise ve Sinagoglar",{"amenity":{"place_of_worship"}}),
 ("petshop","Evcil Hayvan Mağazaları",{"shop":{"pet"}}),("kitapci","Kitapçı ve Kırtasiyeler",{"shop":{"books","stationery"}}),("giyim","Giyim ve Ayakkabı Mağazaları",{"shop":{"clothes","shoes"}}),
 ("elektronik","Elektronik ve Telefon Mağazaları",{"shop":{"electronics","mobile_phone","computer"}}),("yapi_market","Yapı Market ve Nalburlar",{"shop":{"hardware","doityourself","paint"}}),("mobilya","Mobilya Mağazaları",{"shop":{"furniture"}}),
 ("kuyumcu","Kuyumcular",{"shop":{"jewelry"}}),("optik","Gözlükçüler",{"shop":{"optician"}}),("bar","Bar ve Gece Kulüpleri",{"amenity":{"bar","pub","nightclub"}}),("arac_kiralama","Araç Kiralama",{"amenity":{"car_rental"}}),
 ("surucu_kursu","Sürücü Kursları",{"amenity":{"driving_school"}}),("bisiklet_parki","Bisiklet Parkı ve Kiralama",{"amenity":{"bicycle_parking","bicycle_rental"}}),("sosyal_hizmet","Huzurevleri ve Sosyal Hizmet Merkezleri",{"amenity":{"nursing_home","social_facility"}}),
 ("oto_yikama","Oto Yıkama",{"amenity":{"car_wash"}}),("emlak","Emlak Ofisleri",{"office":{"estate_agent"}}),
 ("ilce_siniri","İlçe Sınırları",None),("mahalle_siniri","Mahalle ve Köy Sınırları",None),
]
def uyan(t):
    """Etiket sözlüğüne uyan katman kimlikleri."""
    o=[]
    for kid,_,kural in K:
        if kural and any(a in t and (d is None or t[a] in d) and t[a]!="no" for a,d in kural.items()): o.append(kid)
    if "cami" in o and t.get("religion","muslim")!="muslim": o.remove("cami")
    if "kilise" in o and t.get("religion") not in ("christian","jewish"): o.remove("kilise")
    if "metro" in o and "tren_istasyonu" in o: o.remove("tren_istasyonu")
    if "kopru" in o and not ("highway" in t or "railway" in t): o.remove("kopru")
    if "tunel" in o and not ("highway" in t or "railway" in t): o.remove("tunel")
    if "spor" in o and t.get("access")=="private": o.remove("spor")
    return o
