#!/usr/bin/env python3
"""Generate the gettext template, all official catalogs and inline translations.

This is a maintenance tool, not a runtime translation loader. The generated
po/*.po files are committed so that apkg, compile-locales.sh and the upstream
lib/verify-localizations.py can consume them without running this script.
"""

from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "anduinos-gui-maker"
SOURCE_LANGUAGE = "en_US"

# Canonical message order used by the translation matrix below.
MESSAGES = [
    "AnduinOS GUI Maker",                              # 0
    "Configure and build AnduinOS ISO images",         # 1
    "Workspace",                                       # 2
    "Select...",                                       # 3
    "Clone AnduinOS-2",                                # 4
    "Save configuration",                              # 5
    "Install dependencies (Polkit)",                   # 6
    "Build in terminal",                               # 7
    "Build",                                           # 8
    "Build log",                                       # 9
    "Build started. Follow the log for progress.",     # 10
    "Cloning AnduinOS-2 workspace...",                 # 11
    "Configuration saved.",                            # 12
    "No supported terminal emulator found",            # 13
    "Show build log window",                           # 14
    "Workspace is missing. Clone it before building.", # 15
    "System",                                          # 16
    "Repositories",                                    # 17
    "Language and region",                             # 18
    "Build environment",                               # 19
    "Ubuntu suite",                                    # 20
    "Distribution name",                               # 21
    "Display name",                                    # 22
    "Version",                                         # 23
    "Architecture",                                    # 24
    "APT mirror",                                      # 25
    "APKG server",                                     # 26
    "Signing certificate",                             # 27
    "APT config package",                              # 28
    "Language pack codes",                             # 29
    "Live regions",                                    # 30
    "Frontend",                                        # 31
    "Build locale",                                    # 32
    "Build language",                                  # 33
    "Language list",                                   # 34
]

# Language policy of AnduinOS: 29 entries, en_US is the source language.
LANGUAGES = {
    "ar": "العربية", "zh_CN": "中文(简体)", "zh_HK": "中文 (香港)",
    "zh_TW": "中文(繁體)", "da": "Dansk", "nl": "Nederlands",
    "en_US": "English (United States)", "en_GB": "English (United Kingdom)",
    "fi": "Suomi", "fr": "Français", "de": "Deutsch", "el": "Ελληνικά",
    "hr": "Hrvatski", "hi": "हिन्दी", "id": "Bahasa Indonesia",
    "it": "Italiano", "ja": "日本語", "ko": "한국어", "pl": "Polski",
    "pt": "Português", "pt_BR": "Português do Brasil", "ro": "Română",
    "ru": "Русский", "es": "Español", "sv": "Svenska", "th": "ภาษาไทย",
    "tr": "Türkçe", "uk": "Українська", "vi": "Tiếng Việt",
}

T: dict[str, list[str]] = {
    "ar": [
        "AnduinOS GUI Maker", "تكوين وبناء صور ISO لـ AnduinOS", "مساحة العمل", "تحديد...",
        "استنساخ AnduinOS-2", "حفظ التهيئة", "تثبيت التبعيات (Polkit)", "البناء في الطرفية",
        "بناء", "سجل البناء", "بدأ البناء. تابع السجل لمعرفة التقدم.", "جارٍ استنساخ مساحة عمل AnduinOS-2...",
        "تم حفظ التهيئة.", "لم يتم العثور على محاكي طرفية مدعوم", "إظهار نافذة سجل البناء",
        "مساحة العمل مفقودة. قم باستنساخها قبل البناء.", "النظام", "المستودعات", "اللغة والمنطقة",
        "بيئة البناء", "سلسلة Ubuntu", "اسم التوزيعة", "الاسم المعروض", "الإصدار", "المعمارية",
        "مرآة APT", "خادم APKG", "شهادة التوقيع", "حزمة تهيئة APT", "رموز حزم اللغات",
        "مناطق البث المباشر", "الواجهة الأمامية", "لغة البناء", "لغة بيئة البناء", "قائمة اللغات",
    ],
    "zh_CN": [
        "AnduinOS 图形配置器", "配置并构建 AnduinOS ISO 镜像", "工作目录", "选择...",
        "克隆 AnduinOS-2", "保存配置", "安装依赖 (Polkit)", "在终端中构建", "构建", "构建日志",
        "构建已开始。请查看日志了解进度。", "正在克隆 AnduinOS-2 工作目录...", "配置已保存。",
        "未找到受支持的终端模拟器", "显示构建日志窗口", "工作目录不存在。请先克隆后再构建。",
        "系统", "软件源", "语言与区域", "构建环境", "Ubuntu 套件", "发行版名称", "显示名称",
        "版本", "架构", "APT 镜像", "APKG 服务器", "签名证书", "APT 配置包", "语言包代码",
        "Live 区域", "前端", "构建区域设置", "构建语言", "语言列表",
    ],
    "zh_HK": [
        "AnduinOS 圖形設定器", "設定並建置 AnduinOS ISO 映像", "工作目錄", "選擇...",
        "複製 AnduinOS-2", "儲存設定", "安裝相依套件 (Polkit)", "在終端機中建置", "建置", "建置記錄",
        "建置已開始。請查看記錄以瞭解進度。", "正在複製 AnduinOS-2 工作目錄...", "設定已儲存。",
        "找不到支援的終端機模擬器", "顯示建置記錄視窗", "工作目錄不存在。請先複製再建置。",
        "系統", "套件庫", "語言與地區", "建置環境", "Ubuntu 套件", "發行版名稱", "顯示名稱",
        "版本", "架構", "APT 映像站台", "APKG 伺服器", "簽章憑證", "APT 設定套件", "語言套件代碼",
        "Live 地區", "前端", "建置地區設定", "建置語言", "語言清單",
    ],
    "zh_TW": [
        "AnduinOS 圖形設定器", "設定並建置 AnduinOS ISO 映像檔", "工作目錄", "選擇...",
        "複製 AnduinOS-2", "儲存設定", "安裝相依套件 (Polkit)", "在終端機中建置", "建置", "建置記錄",
        "建置已開始。請查看記錄以瞭解進度。", "正在複製 AnduinOS-2 工作目錄...", "設定已儲存。",
        "找不到支援的終端機模擬器", "顯示建置記錄視窗", "工作目錄不存在。請先複製再建置。",
        "系統", "套件庫", "語言與地區", "建置環境", "Ubuntu 套件", "發行版名稱", "顯示名稱",
        "版本", "架構", "APT 映像站", "APKG 伺服器", "簽章憑證", "APT 設定套件", "語言套件代碼",
        "Live 地區", "前端", "建置地區設定", "建置語言", "語言清單",
    ],
    "da": [
        "AnduinOS GUI Maker", "Konfigurer og byg AnduinOS ISO-afbilleder", "Arbejdsområde", "Vælg...",
        "Klon AnduinOS-2", "Gem konfiguration", "Installer afhængigheder (Polkit)", "Byg i terminal",
        "Byg", "Bygningslog", "Bygget startet. Følg loggen for fremdrift.", "Kloner AnduinOS-2-arbejdsområdet...",
        "Konfiguration gemt.", "Ingen understøttet terminalemulator fundet", "Vis bygningslogvindue",
        "Arbejdsområdet mangler. Klon det før bygning.", "System", "Pakkekilder", "Sprog og region",
        "Bygningsmiljø", "Ubuntu-udgave", "Distributionens navn", "Vist navn", "Version", "Arkitektur",
        "APT-spejl", "APKG-server", "Signaturcertifikat", "APT-konfigurationspakke", "Sprogpakkekoder",
        "Live-regioner", "Frontend", "Byggelokal", "Bygningssprog", "Sprogliste",
    ],
    "nl": [
        "AnduinOS GUI Maker", "AnduinOS ISO-images configureren en bouwen", "Werkruimte", "Selecteren...",
        "AnduinOS-2 klonen", "Configuratie opslaan", "Afhankelijkheden installeren (Polkit)", "Bouwen in terminal",
        "Bouwen", "Bouwlogboek", "Bouw gestart. Volg het logboek voor de voortgang.", "AnduinOS-2-werkruimte klonen...",
        "Configuratie opgeslagen.", "Geen ondersteunde terminalemulator gevonden", "Bouwlogboekvenster tonen",
        "Werkruimte ontbreekt. Kloon deze eerst voordat u bouwt.", "Systeem", "Pakketbronnen", "Taal en regio",
        "Bouwomgeving", "Ubuntu-reeks", "Naam van distributie", "Weergavenaam", "Versie", "Architectuur",
        "APT-spiegel", "APKG-server", "Ondertekeningscertificaat", "APT-configuratiepakket", "Taalpakketcodes",
        "Live-regio's", "Frontend", "Bouwlocale", "Bouwtaal", "Taallijst",
    ],
    "en_US": list(MESSAGES),
    "en_GB": [
        "AnduinOS GUI Maker", "Configure and build AnduinOS ISO images", "Workspace", "Select...",
        "Clone AnduinOS-2", "Save configuration", "Install dependencies (Polkit)", "Build in terminal",
        "Build", "Build log", "Build started. Follow the log for progress.", "Cloning AnduinOS-2 workspace...",
        "Configuration saved.", "No supported terminal emulator found", "Show build log window",
        "Workspace is missing. Clone it before building.", "System", "Repositories", "Language and region",
        "Build environment", "Ubuntu suite", "Distribution name", "Display name", "Version", "Architecture",
        "APT mirror", "APKG server", "Signing certificate", "APT config package", "Language pack codes",
        "Live regions", "Frontend", "Build locale", "Build language", "Language list",
    ],
    "fi": [
        "AnduinOS GUI Maker", "Määritä ja rakenna AnduinOS ISO -kuvia", "Työtila", "Valitse...",
        "Kloonaa AnduinOS-2", "Tallenna asetukset", "Asenna riippuvuudet (Polkit)", "Rakenna terminaalissa",
        "Rakenna", "Rakennusloki", "Rakennus aloitettu. Seuraa edistymistä lokista.", "Kloonataan AnduinOS-2-työtilaa...",
        "Asetukset tallennettu.", "Tuettua terminaaliemulaattoria ei löytynyt", "Näytä rakennusloki-ikkuna",
        "Työtilaa ei ole. Kloonaa se ennen rakentamista.", "Järjestelmä", "Pakettilähteet", "Kieli ja alue",
        "Rakennusympäristö", "Ubuntu-julkaisu", "Jakelun nimi", "Näyttönimi", "Versio", "Arkkitehtuuri",
        "APT-peili", "APKG-palvelin", "Allekirjoitusvarmenne", "APT-asetuspaketti", "Kielipakettikoodit",
        "Live-alueet", "Frontend", "Rakennusympäristön kieli", "Rakennuskieli", "Kielilista",
    ],
    "fr": [
        "AnduinOS GUI Maker", "Configurer et construire des images ISO AnduinOS", "Espace de travail", "Sélectionner...",
        "Cloner AnduinOS-2", "Enregistrer la configuration", "Installer les dépendances (Polkit)", "Construire dans le terminal",
        "Construire", "Journal de construction", "Construction lancée. Suivez le journal pour la progression.", "Clonage de l'espace de travail AnduinOS-2...",
        "Configuration enregistrée.", "Aucun émulateur de terminal pris en charge trouvé", "Afficher la fenêtre du journal de construction",
        "Espace de travail manquant. Clonez-le avant de construire.", "Système", "Dépôts", "Langue et région",
        "Environnement de construction", "Suite Ubuntu", "Nom de la distribution", "Nom affiché", "Version", "Architecture",
        "Miroir APT", "Serveur APKG", "Certificat de signature", "Paquet de configuration APT", "Codes des paquets de langues",
        "Régions Live", "Frontend", "Locale de construction", "Langue de construction", "Liste des langues",
    ],
    "de": [
        "AnduinOS GUI Maker", "AnduinOS ISO-Abbilder konfigurieren und erstellen", "Arbeitsbereich", "Auswählen...",
        "AnduinOS-2 klonen", "Konfiguration speichern", "Abhängigkeiten installieren (Polkit)", "Im Terminal erstellen",
        "Erstellen", "Erstellungsprotokoll", "Erstellung gestartet. Den Fortschritt im Protokoll verfolgen.", "AnduinOS-2-Arbeitsbereich wird geklont...",
        "Konfiguration gespeichert.", "Kein unterstützter Terminalemulator gefunden", "Erstellungsprotokollfenster anzeigen",
        "Arbeitsbereich fehlt. Vor dem Erstellen klonen.", "System", "Paketquellen", "Sprache und Region",
        "Erstellungsumgebung", "Ubuntu-Suite", "Name der Distribution", "Anzeigename", "Version", "Architektur",
        "APT-Spiegel", "APKG-Server", "Signaturzertifikat", "APT-Konfigurationspaket", "Sprachpaket-Codes",
        "Live-Regionen", "Frontend", "Erstellungs-Locale", "Erstellungssprache", "Sprachliste",
    ],
    "el": [
        "AnduinOS GUI Maker", "Διαμόρφωση και δημιουργία εικόνων ISO του AnduinOS", "Χώρος εργασίας", "Επιλογή...",
        "Κλωνοποίηση του AnduinOS-2", "Αποθήκευση ρυθμίσεων", "Εγκατάσταση εξαρτήσεων (Polkit)", "Δημιουργία στο τερματικό",
        "Δημιουργία", "Αρχείο καταγραφής δημιουργίας", "Η δημιουργία ξεκίνησε. Παρακολουθήστε την πρόοδο στο αρχείο καταγραφής.", "Κλωνοποίηση του χώρου εργασίας AnduinOS-2...",
        "Οι ρυθμίσεις αποθηκεύτηκαν.", "Δεν βρέθηκε υποστηριζόμενος εξομοιωτής τερματικού", "Εμφάνιση παραθύρου αρχείου καταγραφής",
        "Ο χώρος εργασίας λείπει. Κλωνοποιήστε τον πριν τη δημιουργία.", "Σύστημα", "Αποθετήρια", "Γλώσσα και περιοχή",
        "Περιβάλλον δημιουργίας", "Σειρά Ubuntu", "Όνομα διανομής", "Εμφανιζόμενο όνομα", "Έκδοση", "Αρχιτεκτονική",
        "Καθρέφτης APT", "Διακομιστής APKG", "Πιστοποιητικό υπογραφής", "Πακέτο ρυθμίσεων APT", "Κωδικοί πακέτων γλώσσας",
        "Περιοχές Live", "Frontend", "Τοπικότητα δημιουργίας", "Γλώσσα δημιουργίας", "Λίστα γλωσσών",
    ],
    "hr": [
        "AnduinOS GUI Maker", "Konfigurirajte i izgradite AnduinOS ISO slike", "Radni prostor", "Odaberi...",
        "Kloniraj AnduinOS-2", "Spremi konfiguraciju", "Instaliraj zavisnosti (Polkit)", "Izgradi u terminalu",
        "Izgradi", "Dnevnik izgradnje", "Izgradnja je počela. Pratite napredak u dnevniku.", "Kloniranje radnog prostora AnduinOS-2...",
        "Konfiguracija je spremljena.", "Nije pronađen podržani terminalski emulator", "Prikaži prozor dnevnika izgradnje",
        "Radni prostor nedostaje. Klonirajte ga prije izgradnje.", "Sustav", "Skladišta paketa", "Jezik i regija",
        "Okruženje za izgradnju", "Ubuntu serija", "Naziv distribucije", "Prikazani naziv", "Verzija", "Arhitektura",
        "APT ogledalo", "APKG poslužitelj", "Potpisni certifikat", "APT konfiguracijski paket", "Kodovi jezičnih paketa",
        "Live regije", "Frontend", "Lokalitet izgradnje", "Jezik izgradnje", "Popis jezika",
    ],
    "hi": [
        "AnduinOS GUI Maker", "AnduinOS ISO इमेज को कॉन्फ़िगर और बिल्ड करें", "कार्यक्षेत्र", "चुनें...",
        "AnduinOS-2 को क्लोन करें", "कॉन्फ़िगरेशन सहेजें", "निर्भरताएँ इंस्टॉल करें (Polkit)", "टर्मिनल में बिल्ड करें",
        "बिल्ड", "बिल्ड लॉग", "बिल्ड शुरू हो गया। प्रगति के लिए लॉग देखें।", "AnduinOS-2 कार्यक्षेत्र को क्लोन किया जा रहा है...",
        "कॉन्फ़िगरेशन सहेजा गया।", "कोई समर्थित टर्मिनल एमुलेटर नहीं मिला", "बिल्ड लॉग विंडो दिखाएँ",
        "कार्यक्षेत्र मौजूद नहीं है। बिल्ड से पहले इसे क्लोन करें।", "सिस्टम", "रिपॉजिटरी", "भाषा और क्षेत्र",
        "बिल्ड वातावरण", "Ubuntu श्रृंखला", "डिस्ट्रो का नाम", "प्रदर्शित नाम", "संस्करण", "आर्किटेक्चर",
        "APT मिरर", "APKG सर्वर", "हस्ताक्षर प्रमाणपत्र", "APT कॉन्फ़िगरेशन पैकेज", "भाषा पैकेज कोड",
        "लाइव क्षेत्र", "फ़्रंटएंड", "बिल्ड लोकेल", "बिल्ड भाषा", "भाषा सूची",
    ],
    "id": [
        "AnduinOS GUI Maker", "Konfigurasi dan bangun image ISO AnduinOS", "Ruang kerja", "Pilih...",
        "Klon AnduinOS-2", "Simpan konfigurasi", "Instal dependensi (Polkit)", "Bangun di terminal",
        "Bangun", "Log pembangunan", "Pembangunan dimulai. Ikuti log untuk progresnya.", "Mengklon ruang kerja AnduinOS-2...",
        "Konfigurasi tersimpan.", "Tidak ada emulator terminal yang didukung", "Tampilkan jendela log pembangunan",
        "Ruang kerja tidak ada. Klon terlebih dahulu sebelum membangun.", "Sistem", "Repositori", "Bahasa dan wilayah",
        "Lingkungan pembangunan", "Seri Ubuntu", "Nama distribusi", "Nama tampilan", "Versi", "Arsitektur",
        "Mirror APT", "Server APKG", "Sertifikat penandatanganan", "Paket konfigurasi APT", "Kode paket bahasa",
        "Wilayah Live", "Frontend", "Lokale pembangunan", "Bahasa pembangunan", "Daftar bahasa",
    ],
    "it": [
        "AnduinOS GUI Maker", "Configura e crea immagini ISO di AnduinOS", "Area di lavoro", "Seleziona...",
        "Clona AnduinOS-2", "Salva configurazione", "Installa le dipendenze (Polkit)", "Crea nel terminale",
        "Crea", "Registro di creazione", "Creazione avviata. Segui il registro per lo stato.", "Clonazione dell'area di lavoro AnduinOS-2...",
        "Configurazione salvata.", "Nessun emulatore di terminale supportato trovato", "Mostra la finestra del registro di creazione",
        "Area di lavoro mancante. Clonarla prima di creare.", "Sistema", "Repository", "Lingua e regione",
        "Ambiente di creazione", "Serie Ubuntu", "Nome della distribuzione", "Nome visualizzato", "Versione", "Architettura",
        "Mirror APT", "Server APKG", "Certificato di firma", "Pacchetto di configurazione APT", "Codici dei pacchetti linguistici",
        "Regioni Live", "Frontend", "Locale di creazione", "Lingua di creazione", "Elenco lingue",
    ],
    "ja": [
        "AnduinOS GUI Maker", "AnduinOS ISO イメージの設定とビルド", "ワークスペース", "選択...",
        "AnduinOS-2 をクローン", "設定を保存", "依存関係をインストール (Polkit)", "端末でビルド",
        "ビルド", "ビルドログ", "ビルドを開始しました。進行状況はログを確認してください。", "AnduinOS-2 ワークスペースをクローン中...",
        "設定を保存しました。", "対応する端末エミュレータが見つかりません", "ビルドログ ウィンドウを表示",
        "ワークスペースがありません。ビルド前にクローンしてください。", "システム", "リポジトリ", "言語と地域",
        "ビルド環境", "Ubuntu スイート", "ディストリビューション名", "表示名", "バージョン", "アーキテクチャ",
        "APT ミラー", "APKG サーバー", "署名証明書", "APT 設定パッケージ", "言語パック コード",
        "ライブ地域", "フロントエンド", "ビルド ロケール", "ビルド言語", "言語リスト",
    ],
    "ko": [
        "AnduinOS GUI Maker", "AnduinOS ISO 이미지 구성 및 빌드", "작업 공간", "선택...",
        "AnduinOS-2 복제", "구성 저장", "종속성 설치 (Polkit)", "터미널에서 빌드",
        "빌드", "빌드 로그", "빌드가 시작되었습니다. 진행 상황은 로그를 확인하세요.", "AnduinOS-2 작업 공간 복제 중...",
        "구성이 저장되었습니다.", "지원되는 터미널 에뮬레이터를 찾을 수 없습니다", "빌드 로그 창 표시",
        "작업 공간이 없습니다. 빌드 전에 복제하세요.", "시스템", "저장소", "언어 및 지역",
        "빌드 환경", "Ubuntu 시리즈", "배포판 이름", "표시 이름", "버전", "아키텍처",
        "APT 미러", "APKG 서버", "서명 인증서", "APT 구성 패키지", "언어 팩 코드",
        "라이브 지역", "프런트엔드", "빌드 로케일", "빌드 언어", "언어 목록",
    ],
    "pl": [
        "AnduinOS GUI Maker", "Konfiguruj i buduj obrazy ISO AnduinOS", "Obszar roboczy", "Wybierz...",
        "Klonuj AnduinOS-2", "Zapisz konfigurację", "Zainstaluj zależności (Polkit)", "Buduj w terminalu",
        "Buduj", "Dziennik budowania", "Budowanie rozpoczęte. Postęp śledź w dzienniku.", "Klonowanie obszaru roboczego AnduinOS-2...",
        "Konfiguracja zapisana.", "Nie znaleziono obsługiwanego emulatora terminala", "Pokaż okno dziennika budowania",
        "Brak obszaru roboczego. Sklonuj go przed budowaniem.", "System", "Repozytoria", "Język i region",
        "Środowisko budowania", "Seria Ubuntu", "Nazwa dystrybucji", "Nazwa wyświetlana", "Wersja", "Architektura",
        "Lustro APT", "Serwer APKG", "Certyfikat podpisu", "Pakiet konfiguracji APT", "Kody pakietów językowych",
        "Regiony Live", "Frontend", "Lokalizacja budowania", "Język budowania", "Lista języków",
    ],
    "pt": [
        "AnduinOS GUI Maker", "Configurar e criar imagens ISO do AnduinOS", "Área de trabalho", "Selecionar...",
        "Clonar AnduinOS-2", "Guardar configuração", "Instalar dependências (Polkit)", "Criar no terminal",
        "Criar", "Registo de criação", "A criação começou. Acompanhe o progresso no registo.", "A clonar a área de trabalho AnduinOS-2...",
        "Configuração guardada.", "Não foi encontrado qualquer emulador de terminal suportado", "Mostrar janela do registo de criação",
        "A área de trabalho está ausente. Clone-a antes de criar.", "Sistema", "Repositórios", "Idioma e região",
        "Ambiente de criação", "Série Ubuntu", "Nome da distribuição", "Nome apresentado", "Versão", "Arquitetura",
        "Espelho APT", "Servidor APKG", "Certificado de assinatura", "Pacote de configuração APT", "Códigos dos pacotes de idioma",
        "Regiões Live", "Frontend", "Locale de criação", "Idioma de criação", "Lista de idiomas",
    ],
    "pt_BR": [
        "AnduinOS GUI Maker", "Configurar e criar imagens ISO do AnduinOS", "Área de trabalho", "Selecionar...",
        "Clonar AnduinOS-2", "Salvar configuração", "Instalar dependências (Polkit)", "Criar no terminal",
        "Criar", "Log de criação", "Criação iniciada. Acompanhe o progresso no log.", "Clonando a área de trabalho AnduinOS-2...",
        "Configuração salva.", "Nenhum emulador de terminal compatível encontrado", "Mostrar janela do log de criação",
        "Área de trabalho ausente. Clone-a antes de criar.", "Sistema", "Repositórios", "Idioma e região",
        "Ambiente de criação", "Série Ubuntu", "Nome da distribuição", "Nome exibido", "Versão", "Arquitetura",
        "Espelho APT", "Servidor APKG", "Certificado de assinatura", "Pacote de configuração APT", "Códigos dos pacotes de idioma",
        "Regiões Live", "Frontend", "Locale de criação", "Idioma de criação", "Lista de idiomas",
    ],
    "ro": [
        "AnduinOS GUI Maker", "Configurează și construiește imagini ISO AnduinOS", "Spațiu de lucru", "Selectează...",
        "Clonează AnduinOS-2", "Salvează configurația", "Instalează dependențele (Polkit)", "Construiește în terminal",
        "Construiește", "Jurnal de construire", "Construirea a început. Urmărește progresul în jurnal.", "Clonare spațiu de lucru AnduinOS-2...",
        "Configurația a fost salvată.", "Nu a fost găsit niciun emulator de terminal acceptat", "Afișează fereastra jurnalului de construire",
        "Spațiul de lucru lipsește. Clonează-l înainte de construire.", "Sistem", "Depozite", "Limbă și regiune",
        "Mediu de construire", "Seria Ubuntu", "Numele distribuției", "Nume afișat", "Versiune", "Arhitectură",
        "Oglinda APT", "Server APKG", "Certificat de semnare", "Pachet de configurare APT", "Coduri pachete de limbă",
        "Regiuni Live", "Frontend", "Localitate de construire", "Limba de construire", "Lista limbilor",
    ],
    "ru": [
        "AnduinOS GUI Maker", "Настройка и сборка ISO-образов AnduinOS", "Рабочее пространство", "Выбрать...",
        "Клонировать AnduinOS-2", "Сохранить конфигурацию", "Установить зависимости (Polkit)", "Сборка в терминале",
        "Сборка", "Журнал сборки", "Сборка начата. Следите за ходом в журнале.", "Клонирование рабочего пространства AnduinOS-2...",
        "Конфигурация сохранена.", "Поддерживаемый эмулятор терминала не найден", "Показать окно журнала сборки",
        "Рабочее пространство отсутствует. Клонируйте его перед сборкой.", "Система", "Репозитории", "Язык и регион",
        "Среда сборки", "Серия Ubuntu", "Название дистрибутива", "Отображаемое имя", "Версия", "Архитектура",
        "Зеркало APT", "Сервер APKG", "Сертификат подписи", "Пакет конфигурации APT", "Коды языковых пакетов",
        "Регионы Live", "Frontend", "Локаль сборки", "Язык сборки", "Список языков",
    ],
    "es": [
        "AnduinOS GUI Maker", "Configurar y crear imágenes ISO de AnduinOS", "Espacio de trabajo", "Seleccionar...",
        "Clonar AnduinOS-2", "Guardar configuración", "Instalar dependencias (Polkit)", "Crear en el terminal",
        "Crear", "Registro de creación", "La creación ha comenzado. Siga el progreso en el registro.", "Clonando el espacio de trabajo AnduinOS-2...",
        "Configuración guardada.", "No se encontró ningún emulador de terminal compatible", "Mostrar la ventana del registro de creación",
        "Falta el espacio de trabajo. Clónelo antes de crear.", "Sistema", "Repositorios", "Idioma y región",
        "Entorno de creación", "Serie Ubuntu", "Nombre de la distribución", "Nombre mostrado", "Versión", "Arquitectura",
        "Espejo APT", "Servidor APKG", "Certificado de firma", "Paquete de configuración APT", "Códigos de paquetes de idioma",
        "Regiones Live", "Frontend", "Locale de creación", "Idioma de creación", "Lista de idiomas",
    ],
    "sv": [
        "AnduinOS GUI Maker", "Konfigurera och bygg AnduinOS ISO-avbilder", "Arbetsyta", "Välj...",
        "Klona AnduinOS-2", "Spara konfiguration", "Installera beroenden (Polkit)", "Bygg i terminalen",
        "Bygg", "Bygglogg", "Bygget har startat. Följ förloppet i loggen.", "Klonar AnduinOS-2-arbetsytan...",
        "Konfigurationen sparades.", "Ingen kompatibel terminalemulator hittades", "Visa byggloggfönstret",
        "Arbetsytan saknas. Klona den före bygget.", "System", "Paketkällor", "Språk och region",
        "Byggmiljö", "Ubuntu-serie", "Distributionens namn", "Visningsnamn", "Version", "Arkitektur",
        "APT-spegel", "APKG-server", "Signeringscertifikat", "APT-konfigurationspaket", "Språkpaketkoder",
        "Live-regioner", "Frontend", "Bygglokal", "Byggspråk", "Språklista",
    ],
    "th": [
        "AnduinOS GUI Maker", "กำหนดค่าและสร้างภาพ ISO ของ AnduinOS", "พื้นที่ทำงาน", "เลือก...",
        "โคลน AnduinOS-2", "บันทึกการกำหนดค่า", "ติดตั้งส่วนพึ่งพา (Polkit)", "สร้างในเทอร์มินัล",
        "สร้าง", "บันทึกการสร้าง", "เริ่มการสร้างแล้ว ติดตามความคืบหน้าในบันทึก", "กำลังโคลนพื้นที่ทำงาน AnduinOS-2...",
        "บันทึกการกำหนดค่าแล้ว", "ไม่พบโปรแกรมจำลองเทอร์มินัลที่รองรับ", "แสดงหน้าต่างบันทึกการสร้าง",
        "ไม่มีพื้นที่ทำงาน กรุณาโคลนก่อนสร้าง", "ระบบ", "ที่เก็บแพ็กเกจ", "ภาษาและภูมิภาค",
        "สภาพแวดล้อมการสร้าง", "ชุด Ubuntu", "ชื่อการแจกจ่าย", "ชื่อที่แสดง", "เวอร์ชัน", "สถาปัตยกรรม",
        "กระจก APT", "เซิร์ฟเวอร์ APKG", "ใบรับรองการเซ็น", "แพ็กเกจกำหนดค่า APT", "รหัสแพ็กเกจภาษา",
        "ภูมิภาคแบบสด", "ส่วนหน้า", "ตำแหน่งเฉพาะที่การสร้าง", "ภาษาการสร้าง", "รายการภาษา",
    ],
    "tr": [
        "AnduinOS GUI Maker", "AnduinOS ISO görüntülerini yapılandır ve oluştur", "Çalışma alanı", "Seç...",
        "AnduinOS-2'yi klonla", "Yapılandırmayı kaydet", "Bağımlılıkları kur (Polkit)", "Terminalde oluştur",
        "Oluştur", "Oluşturma günlüğü", "Oluşturma başladı. İlerlemeyi günlükten izleyin.", "AnduinOS-2 çalışma alanı klonlanıyor...",
        "Yapılandırma kaydedildi.", "Desteklenen bir terminal emülatörü bulunamadı", "Oluşturma günlüğü penceresini göster",
        "Çalışma alanı eksik. Oluşturmadan önce klonlayın.", "Sistem", "Depolar", "Dil ve bölge",
        "Oluşturma ortamı", "Ubuntu serisi", "Dağıtım adı", "Görünen ad", "Sürüm", "Mimari",
        "APT aynası", "APKG sunucusu", "İmza sertifikası", "APT yapılandırma paketi", "Dil paketi kodları",
        "Canlı bölgeler", "Ön yüz", "Oluşturma yereli", "Oluşturma dili", "Dil listesi",
    ],
    "uk": [
        "AnduinOS GUI Maker", "Налаштування та збірка ISO-образів AnduinOS", "Робочий простір", "Вибрати...",
        "Клонувати AnduinOS-2", "Зберегти конфігурацію", "Встановити залежності (Polkit)", "Збірка в терміналі",
        "Збірка", "Журнал збірки", "Збірку розпочато. Слідкуйте за ходом у журналі.", "Клонування робочого простору AnduinOS-2...",
        "Конфігурацію збережено.", "Підтримуваний емулятор термінала не знайдено", "Показати вікно журналу збірки",
        "Робочий простір відсутній. Клонуйте його перед збіркою.", "Система", "Репозиторії", "Мова та регіон",
        "Середовище збірки", "Серія Ubuntu", "Назва дистрибутива", "Відображуване ім'я", "Версія", "Архітектура",
        "Дзеркало APT", "Сервер APKG", "Сертифікат підпису", "Пакет конфігурації APT", "Коди мовних пакетів",
        "Регіони Live", "Frontend", "Локаль збірки", "Мова збірки", "Список мов",
    ],
    "vi": [
        "AnduinOS GUI Maker", "Cấu hình và tạo ảnh ISO AnduinOS", "Không gian làm việc", "Chọn...",
        "Sao chép AnduinOS-2", "Lưu cấu hình", "Cài đặt các phụ thuộc (Polkit)", "Tạo trong terminal",
        "Tạo", "Nhật ký tạo", "Đã bắt đầu tạo. Theo dõi tiến độ trong nhật ký.", "Đang sao chép không gian làm việc AnduinOS-2...",
        "Đã lưu cấu hình.", "Không tìm thấy trình giả lập terminal được hỗ trợ", "Hiện cửa sổ nhật ký tạo",
        "Thiếu không gian làm việc. Hãy sao chép trước khi tạo.", "Hệ thống", "Kho gói", "Ngôn ngữ và khu vực",
        "Môi trường tạo", "Dòng Ubuntu", "Tên bản phân phối", "Tên hiển thị", "Phiên bản", "Kiến trúc",
        "Gương APT", "Máy chủ APKG", "Chứng thư ký", "Gói cấu hình APT", "Mã gói ngôn ngữ",
        "Vùng Live", "Frontend", "Địa phương tạo", "Ngôn ngữ tạo", "Danh sách ngôn ngữ",
    ],
}


def po_quote(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def header(language: str | None = None) -> str:
    lines = [
        'msgid ""',
        'msgstr ""',
        '"Project-Id-Version: %s 1.0.0\\n"' % DOMAIN,
        '"Report-Msgid-Bugs-To: https://github.com/AiursoftWeb/AnduinOS-Packages/issues\\n"',
        '"MIME-Version: 1.0\\n"',
        '"Content-Type: text/plain; charset=UTF-8\\n"',
        '"Content-Transfer-Encoding: 8bit\\n"',
    ]
    if language:
        lines.append('"Language: %s\\n"' % language)
    return "\n".join(lines) + "\n\n"


def write_catalogs() -> None:
    po_dir = ROOT / "po"
    po_dir.mkdir(parents=True, exist_ok=True)
    (po_dir / (DOMAIN + ".pot")).write_text(
        header()
        + "".join('msgid "%s"\nmsgstr ""\n\n' % po_quote(message) for message in MESSAGES),
        encoding="utf-8",
    )
    for code, native in LANGUAGES.items():
        values = T.get(code, MESSAGES)
        if len(values) != len(MESSAGES):
            raise RuntimeError("%s has %d translations, expected %d" % (code, len(values), len(MESSAGES)))
        body = header(code) + '#. %s\n' % native
        for message, translation in zip(MESSAGES, values):
            if not translation.strip():
                raise RuntimeError("%s: empty translation for %r" % (code, message))
            body += 'msgid "%s"\nmsgstr "%s"\n\n' % (
                po_quote(message), po_quote(translation)
            )
        (po_dir / (code + ".po")).write_text(body, encoding="utf-8")


def write_desktop() -> None:
    lines = ["[Desktop Entry]", "Type=Application", "Version=1.0", "Name=" + MESSAGES[0]]
    for code, values in LANGUAGES.items():
        lines.append("Name[%s]=%s" % (code, po_quote(T.get(code, MESSAGES)[0])))
    lines.append("Comment=" + MESSAGES[1])
    for code, values in T.items():
        lines.append("Comment[%s]=%s" % (code, po_quote(values[1])))
    lines += [
        "Exec=anduinos-gui-maker",
        "Icon=com.anduinos.GuiMaker",
        "Categories=System;Utility;",
        "Terminal=false",
        "StartupNotify=true",
        "",
    ]
    (ROOT / "data" / "com.anduinos.GuiMaker.desktop").write_text(
        "\n".join(lines), encoding="utf-8"
    )


def write_policy() -> None:
    def localized(tag: str, index: int) -> str:
        result = ["    <%s>%s</%s>" % (tag, MESSAGES[index], tag)]
        for code, values in T.items():
            result.append(
                '    <%s xml:lang="%s">%s</%s>'
                % (tag, code, values[index], tag)
            )
        return "\n".join(result)

    content = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE policyconfig PUBLIC "-//freedesktop//DTD PolicyKit Policy Configuration 1.0//EN"
 "http://www.freedesktop.org/standards/PolicyKit/1/policyconfig.dtd">
<policyconfig>
  <vendor>AnduinOS</vendor>
  <vendor_url>https://www.anduinos.com</vendor_url>
  <action id="com.anduinos.gui-maker.install-dependencies">
%s
%s
    <defaults>
      <allow_any>auth_admin_keep</allow_any>
      <allow_inactive>auth_admin_keep</allow_inactive>
      <allow_active>auth_admin_keep</allow_active>
    </defaults>
    <annotate key="org.freedesktop.policykit.exec.path">/usr/lib/anduinos-gui-maker/helper</annotate>
  </action>
</policyconfig>
""" % (localized("description", 1), localized("message", 6))
    (ROOT / "data" / "com.anduinos.GuiMaker.policy").write_text(content, encoding="utf-8")


def verify_source_messages() -> None:
    """Ensure every literal _('...') in src/ is present in the template."""
    found: set[str] = set()
    for path in (ROOT / "src").glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "_"
                and node.args
                and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str)
            ):
                found.add(node.args[0].value)
    missing = found - set(MESSAGES)
    if missing:
        raise RuntimeError("Messages missing from template: %s" % sorted(missing))


if __name__ == "__main__":
    if set(T) != set(LANGUAGES):
        raise RuntimeError("Translation matrix does not match language policy")
    verify_source_messages()
    write_catalogs()
    write_desktop()
    write_policy()
    print("Generated %d catalogs for %d languages." % (len(T), len(MESSAGES)))
