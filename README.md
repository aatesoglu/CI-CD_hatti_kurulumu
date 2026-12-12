# CI/CD Hattı Kurulumu

![CI-CD](https://github.com/aatesoglu/CI-CD_hatti_kurulumu/actions/workflows/ci-cd.yml/badge.svg)

**Ders:** Bulut Bilişim – Final Projesi\
**Hazırlayan:** Azra ATEŞOĞLU – 231118063\
**Danışman:** Enes ÇELİK\
**Canlı uygulama:** https://ci-cd-hatti-kurulumu.onrender.com/health \
**Demo videosu:** [_video bağlantısı buraya eklenecek_](https://youtu.be/imAD-JLU-Ow)

---

## İçindekiler

1. [Giriş ve Amaç](#1-giriş-ve-amaç)
2. [Kullanılan Teknolojiler](#2-kullanılan-teknolojiler)
3. [Sistem Mimarisi](#3-sistem-mimarisi)
4. [Uygulama ve Testler](#4-uygulama-ve-testler)
5. [Pipeline Tasarımı](#5-pipeline-tasarımı)
6. [Kurulum](#6-kurulum)
7. [Sonuçlar](#7-sonuçlar)
8. [Maliyet Analizi ve Harcama Özeti](#8-maliyet-analizi-ve-harcama-özeti)
9. [Yapay Zekâ Kullanım Beyanı](#9-yapay-zekâ-kullanım-beyanı)
10. [Ek: Bulut Konsolu Ekran Görüntüleri](#ek-bulut-konsolu-ekran-görüntüleri)

---

## 1. Giriş ve Amaç

Yazılım geliştirme sürecinde kodun test edilmesi, paketlenmesi ve sunucuya yüklenmesi elle yapıldığında hem zaman alır hem de hataya açıktır. Bir geliştiricinin testleri çalıştırmayı unutması ya da hatalı bir sürümü yanlışlıkla yayına alması, kullanıcıların doğrudan etkilendiği sorunlara yol açabilir. CI/CD (Continuous Integration / Continuous Delivery–Deployment, Sürekli Entegrasyon / Sürekli Teslim–Dağıtım) yaklaşımı bu adımları otomatikleştirerek bu riski ortadan kaldırmayı hedefler.

**Sürekli Entegrasyon (CI)**, geliştiricilerin yaptığı her değişikliğin ortak depoya gönderildiği anda otomatik olarak derlenmesi ve test edilmesidir. Böylece hatalar, kod birikip karmaşıklaşmadan, ortaya çıktıkları anda yakalanır. **Sürekli Dağıtım (CD)** ise testlerden başarıyla geçen kodun insan müdahalesi olmadan canlı ortama aktarılmasıdır. İkisi birlikte, koddan kullanıcıya uzanan yolu güvenilir ve tekrarlanabilir bir "hat" (pipeline) haline getirir.

Bu projenin amacı, küçük bir web uygulaması için uçtan uca çalışan bir CI/CD hattı kurmaktır. Hedeflenen davranış şudur:

- Depoya yapılan her kod gönderiminde (push) otomatik testler çalışır.
- Testler başarılıysa uygulama Docker ile paketlenir ve bulut platformuna otomatik olarak dağıtılır.
- Testlerden biri bile başarısız olursa hat durur, dağıtım yapılmaz ve canlıdaki sürüm değişmeden çalışmaya devam eder.

Projenin beklenen çıktıları olan **çalışan bir pipeline** ve **başarısız bir testin dağıtımı durdurduğunu gösteren örnek**, [Ek: Bulut Konsolu Ekran Görüntüleri](#ek-bulut-konsolu-ekran-görüntüleri) bölümünde ekran görüntüleriyle belgelenmiştir.

---

## 2. Kullanılan Teknolojiler

| Teknoloji               | Projedeki rolü                                                                      |
| ----------------------- | ----------------------------------------------------------------------------------- |
| **Python 3.12 + Flask** | Pipeline'ın test edip dağıttığı örnek REST API uygulaması                           |
| **Gunicorn**            | Uygulamayı üretim ortamında çalıştıran WSGI sunucusu                                |
| **pytest**              | Birim ve uç nokta (endpoint) testleri                                               |
| **Docker**              | Uygulamanın tüm bağımlılıklarıyla birlikte taşınabilir bir imaj olarak paketlenmesi |
| **Git ve GitHub**       | Kaynak kodun sürüm kontrolü ve barındırılması                                       |
| **GitHub Actions**      | CI/CD hattının tanımlandığı ve çalıştırıldığı otomasyon platformu                   |
| **GitHub Secrets**      | Dağıtım için gereken gizli adresin koddan ayrı ve şifreli olarak saklanması         |
| **Render**              | Docker konteynerinin çalıştırıldığı bulut platformu (PaaS)                          |

### 2.1 Teknolojilerin seçim gerekçeleri

**Flask**, az kodla anlaşılır bir REST API yazmaya imkân verdiği için seçilmiştir. Projenin odak noktası uygulamanın kendisi değil, onu taşıyan otomasyon hattıdır; bu nedenle uygulama bilinçli olarak sade tutulmuştur.

**Docker**, uygulamanın geliştiricinin bilgisayarında, GitHub Actions sunucusunda ve bulut platformunda birebir aynı ortamda çalışmasını sağlar. "Benim bilgisayarımda çalışıyordu" türündeki ortam farklılıklarından kaynaklanan sorunlar böylece ortadan kalkar.

**GitHub Actions**, kodun zaten GitHub'da bulunması nedeniyle ek bir sunucu kurulumu gerektirmeden doğrudan depoya bağlı çalışabildiği için tercih edilmiştir. Hat, depodaki bir YAML dosyasıyla tanımlandığından kodla birlikte sürüm kontrolünde tutulur.

**Render**, Heroku benzeri bir PaaS (Platform as a Service) bulut platformudur. Sunucu, işletim sistemi ve ağ yönetimini üstlenir; geliştiriciden yalnızca uygulamayı ya da Dockerfile'ı ister ve uygulamaya HTTPS sertifikalı bir adres atar. Projede başlangıçta Microsoft Azure kullanılması planlanmış, ancak hesap doğrulama sorunu nedeniyle Render'a geçilmiştir.

### 2.2 Kullanılan bulut servisleri

Projede iki bulut sağlayıcısının hizmetlerinden yararlanılmıştır:

| Sağlayıcı | Servis                                                   | Kullanım amacı                                                                | Plan                                |
| --------- | -------------------------------------------------------- | ----------------------------------------------------------------------------- | ----------------------------------- |
| Render    | **Web Service** (Docker çalışma ortamı)                  | Uygulamanın Docker konteyneri olarak çalıştırılması ve HTTPS ile yayınlanması | Free instance (0,1 CPU, 512 MB RAM) |
| Render    | **Deploy Hook**                                          | Dağıtımın dışarıdan, pipeline tarafından tetiklenmesi                         | Ücretsiz                            |
| Render    | **Health Check**                                         | `/health` adresi üzerinden servisin düzenli izlenmesi                         | Ücretsiz                            |
| GitHub    | **GitHub Actions** (GitHub-hosted runner, ubuntu-latest) | Test, build ve deploy aşamalarının çalıştırıldığı bulut sanal makineleri      | GitHub Free                         |
| GitHub    | **GitHub Secrets**                                       | Deploy Hook adresinin şifreli saklanması                                      | Ücretsiz                            |
| GitHub    | **Depo barındırma**                                      | Kaynak kodun ve sürüm geçmişinin tutulması                                    | GitHub Free                         |

GitHub Actions, her çalıştırmada GitHub'ın bulutunda geçici bir sanal makine açar, işi bitince bu makineyi siler. Dolayısıyla hattın kendisi de bulut üzerinde çalışmakta, geliştiricinin herhangi bir sunucu kurmasına veya yönetmesine gerek kalmamaktadır.

---

## 3. Sistem Mimarisi

```mermaid
flowchart LR
    Dev["Geliştirici"] -->|git push| Repo["GitHub Deposu<br/>main branch"]
    Repo -->|pipeline tetiklenir| Test

    subgraph GA["GitHub Actions - CI/CD Hattı"]
        Test["1. test<br/>pytest"] -->|başarılı| Build["2. build<br/>docker build"]
        Build -->|başarılı| Deploy["3. deploy<br/>Deploy Hook + Smoke test"]
    end

    Secrets[("GitHub Secrets<br/>RENDER_<br/>DEPLOY_HOOK")] -.-> Deploy
    Deploy -->|POST isteği| Render
    Deploy -.->|smoke test: /health kontrolü| Container

    subgraph RC["Render Bulut Platformu"]
        Render["Render Web Service"] -->|Dockerfile ile build| Container["Docker Konteyneri<br/>Flask + Gunicorn"]
    end

    Repo -.->|kaynak kodu çeker| Render
    Container -->|HTTPS erişim| User["Kullanıcı<br/>/health"]

    Test -->|başarısız| Stop["HAT DURUR<br/>build ve deploy atlanır<br/>canlı sürüm değişmez"]

    style Stop fill:#ffdddd,stroke:#cc0000,color:#990000
    style Secrets fill:#fff4d6,stroke:#c9a227,color:#333333
```

Geliştirici kodu GitHub deposunun `main` dalına gönderdiğinde GitHub Actions üzerinde tanımlı CI/CD hattı otomatik olarak başlar. Hat birbirine bağımlı üç aşamadan oluşur: önce pytest ile testler çalıştırılır; testler başarılıysa uygulamanın Docker imajının sorunsuz oluşturulabildiği doğrulanır; son olarak GitHub Secrets'ta saklanan gizli Deploy Hook adresine istek gönderilerek Render üzerinde dağıtım başlatılır ve ardından bir smoke test ile canlı uygulamanın çalıştığı doğrulanır.

Render, isteği aldığında kaynak kodu GitHub deposundan çeker, depodaki Dockerfile ile imajı oluşturur ve uygulamayı bir Docker konteyneri içinde Gunicorn ile çalıştırır. Kullanıcılar uygulamaya HTTPS üzerinden erişir.

Mimarinin en önemli özelliği diyagramdaki kırmızı kutuda gösterilen davranıştır: testlerden herhangi biri başarısız olursa sonraki aşamalar atlanır, Render'a dağıtım isteği hiç gönderilmez ve canlıdaki sürüm değişmeden çalışmaya devam eder. Bu sayede hatalı kod kullanıcıya ulaşamaz.

Render tarafında **Auto-Deploy özelliği kapatılmıştır**. Bu özellik açık olsaydı Render, depoya gelen her gönderimde testlerin sonucuna bakmadan kendi başına dağıtım yapacak ve hattın koruma işlevi devre dışı kalacaktı. Kapatıldığı için dağıtımı yalnızca, testlerden geçmiş kod için GitHub Actions tetikleyebilir.

---

## 4. Uygulama ve Testler

### 4.1 Uygulama

Pipeline'ın test edip dağıttığı uygulama, görevleri (task) yöneten basit bir REST API'dir. Kaynak kodu `app/main.py` dosyasındadır.

| Yöntem | Uç nokta       | Açıklama                                    | Başarılı cevap             |
| ------ | -------------- | ------------------------------------------- | -------------------------- |
| GET    | `/health`      | Servisin ayakta olup olmadığını bildirir    | `200` – `{"status": "ok"}` |
| GET    | `/tasks`       | Tüm görevleri listeler                      | `200` – görev listesi      |
| POST   | `/tasks`       | Yeni görev ekler, gövde: `{"title": "..."}` | `201` – eklenen görev      |
| GET    | `/add?a=2&b=3` | İki sayıyı toplar                           | `200` – `{"result": 5}`    |

Uygulama, Flask'ın önerdiği **application factory** yapısıyla (`create_app()` fonksiyonu) yazılmıştır. Bu yapı, testlerde her test için temiz bir uygulama örneği oluşturulmasını ve testlerin birbirinden etkilenmemesini sağlar. Görevler bellekte tutulur; bu nedenle uygulama yeniden başladığında liste sıfırlanır. Projenin odağı veri saklama değil dağıtım hattı olduğundan veritabanı kullanılmamıştır.

`add()` fonksiyonu bilinçli olarak uygulamaya eklenmiştir: hem doğrudan birim testiyle hem de `/add` uç noktası üzerinden test edilir ve pipeline'ın hatalı kodu yakaladığını göstermek için kolayca bozulabilecek bir örnek sunar.

`/health` uç noktası, servisin sağlıklı çalıştığını dış dünyaya bildiren bir sağlık kontrolü noktasıdır. Render'da **Health Check Path** olarak tanımlanmıştır; Render bu adrese düzenli istek göndererek servisin ayakta olup olmadığını izler.

### 4.2 Testler

Testler `tests/test_main.py` dosyasında yer alır ve pytest ile çalıştırılır. Toplam 8 test vardır:

| Test                             | Kontrol ettiği davranış                                    |
| -------------------------------- | ---------------------------------------------------------- |
| `test_add`                       | `add(2, 3)` sonucunun `5` olması                           |
| `test_add_negative`              | Negatif sayılarla toplamanın doğru çalışması               |
| `test_health`                    | `/health` adresinin `200` ve `{"status": "ok"}` döndürmesi |
| `test_tasks_initially_empty`     | Başlangıçta görev listesinin boş olması                    |
| `test_create_task`               | Yeni görevin eklenmesi, `201` dönmesi ve listede görünmesi |
| `test_create_task_without_title` | Başlıksız görev isteğinin `400` hatasıyla reddedilmesi     |
| `test_add_endpoint`              | `/add?a=2&b=3` adresinin `{"result": 5}` döndürmesi        |
| `test_add_endpoint_invalid`      | Sayı olmayan girdinin `400` hatasıyla reddedilmesi         |

Testler yalnızca doğru çalışan senaryoları değil, hatalı girdilere verilen cevapları da kontrol eder. Testlerde Flask'ın `test_client()` aracı kullanılır; bu araç gerçek bir sunucu başlatmadan uygulamaya HTTP istekleri gönderebildiği için testler birkaç saniyede tamamlanır.

---

## 5. Pipeline Tasarımı

### 5.1 Pipeline dosyası

Hat, depodaki `.github/workflows/ci-cd.yml` dosyasında tanımlanmıştır:

```yaml
name: CI-CD

on:
  push:
    branches: [main]
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt
      - run: pytest -v

  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: docker build -t cicd-app .

  deploy:
    needs: build
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - name: Render'a dagitimi tetikle
        run: curl -fsS -X POST "${{ secrets.RENDER_DEPLOY_HOOK }}"

      - name: Smoke test
        run: |
          sleep 90
          for i in $(seq 1 10); do
            if curl -fsS https://ci-cd-hatti-kurulumu.onrender.com/health | grep -q "ok"; then
              echo "Smoke test basarili"
              exit 0
            fi
            echo "Deneme $i basarisiz, 30 saniye sonra tekrar"
            sleep 30
          done
          echo "Site 10 denemede cevap vermedi"
          exit 1
```

### 5.2 Tetikleyiciler

`on` bölümü hattın ne zaman çalışacağını belirler. Hat, `main` dalına yapılan her gönderimde ve açılan her pull request'te çalışır. Pull request'lerde testler ve build çalışır ama dağıtım yapılmaz; böylece değişiklikler ana dala girmeden önce kontrol edilebilir.

### 5.3 Aşamalar (job'lar)

**test:** GitHub'ın sağladığı geçici bir Ubuntu sunucusunda depo kodu indirilir (`actions/checkout`), Python 3.12 kurulur (`actions/setup-python`), bağımlılıklar yüklenir ve `pytest -v` ile tüm testler çalıştırılır. Tek bir test bile başarısız olursa pytest hata koduyla sonlanır ve job kırmızı (başarısız) olarak işaretlenir.

**build:** Depodaki Dockerfile ile uygulamanın Docker imajı oluşturulur. Bu aşama, Dockerfile'da veya bağımlılıklarda bir sorun varsa bunu dağıtımdan önce yakalar. Render da aynı Dockerfile'ı kullandığından, burada başarılı olan imajın bulutta da sorunsuz oluşturulması beklenir.

**deploy:** Bu aşama iki adımdan oluşur. `if` koşulu sayesinde yalnızca `main` dalına yapılan gönderimlerde çalışır.

- _Render'a dağıtımı tetikle:_ Render'ın sağladığı Deploy Hook adresine bir HTTP POST isteği gönderilir. Render bu isteği aldığında depodaki güncel kodu çekip yeni sürümü yayına alır.
- _Smoke test:_ Dağıtım isteğinin gönderilmesi, dağıtımın başarılı olduğu anlamına gelmez; Render tarafında uygulama açılırken bir sorun çıkabilir. Bu adım, dağıtımdan sonra canlı uygulamanın gerçekten çalıştığını doğrular. Render'ın yeni sürümü build edip başlatması zaman aldığı için önce 90 saniye beklenir, ardından canlı `/health` adresine 30 saniye arayla en fazla 10 istek gönderilir. Cevapta `ok` değeri bulunursa adım başarıyla (`exit 0`), hiçbir denemede bulunamazsa hata koduyla (`exit 1`) sonlanır ve pipeline kırmızıya döner. Böylece canlı ortamdaki bir sorun da pipeline üzerinden fark edilir.

Smoke test sitenin ayakta ve sağlıklı olduğunu doğrular; ancak cevabın yeni sürümden mi yoksa önceki sürümden mi geldiğini ayırt etmez.

### 5.4 Aşamalar arası bağımlılık: `needs`

Hattın "testler başarısızsa dağıtma" kuralı, `needs` anahtar kelimesiyle kurulmuştur:

```
test  ──(başarılı)──►  build  ──(başarılı)──►  deploy (tetikleme + smoke test)
  │
  └──(başarısız)──►  build ve deploy "skipped" (atlandı)
```

`build: needs: test` ifadesi, build aşamasının yalnızca test aşaması başarıyla bittiğinde başlayacağını söyler. Aynı şekilde `deploy: needs: build`, dağıtımı build'in başarısına bağlar. GitHub Actions, bağımlı olduğu aşaması başarısız olan bir job'ı hiç çalıştırmaz ve "skipped" olarak işaretler. Böylece ayrı bir kontrol kodu yazmaya gerek kalmadan, bir testin başarısız olması tüm zinciri durdurur.

### 5.5 Gizli bilgilerin yönetimi

Render'ın Deploy Hook adresi, içinde gizli bir anahtar barındırır; bu adresi bilen herkes uygulamanın yeniden dağıtılmasını tetikleyebilir. Bu nedenle adres kodun hiçbir yerine yazılmamış, **GitHub Secrets** içinde `RENDER_DEPLOY_HOOK` adıyla saklanmıştır. Pipeline dosyasında yalnızca `${{ secrets.RENDER_DEPLOY_HOOK }}` ifadesiyle bu değere başvurulur.

GitHub Secrets'ta saklanan değerler şifrelenir, kaydedildikten sonra repo sahibi dahil kimse tarafından görüntülenemez, pipeline loglarında otomatik olarak `***` şeklinde maskelenir ve fork'lanan depolardan açılan pull request'lerde erişilemez. Bu sayede depo herkese açık olsa bile dağıtım anahtarı gizli kalır.

### 5.6 Docker yapılandırması

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ ./app
EXPOSE 8000
CMD gunicorn -b 0.0.0.0:${PORT:-8000} app.main:app
```

İmaj, gereksiz paketler içermeyen hafif `python:3.12-slim` temel imajından oluşturulur. Önce yalnızca `requirements.txt` kopyalanıp bağımlılıklar yüklenir, ardından uygulama kodu kopyalanır. Bu sıralama Docker'ın katman önbelleğinden yararlanır: kod değiştiğinde bağımlılıklar değişmediyse yeniden yüklenmez ve build hızlanır. `--no-cache-dir` parametresi pip önbelleğini imaja dahil etmeyerek imaj boyutunu küçültür.

Uygulama, Flask'ın geliştirme sunucusu yerine üretim ortamına uygun **Gunicorn** ile çalıştırılır. `${PORT:-8000}` ifadesi, Render gibi portu `PORT` ortam değişkeniyle bildiren platformlarda o portun, yerel ortamda ise 8000 portunun kullanılmasını sağlar.

---

## 6. Kurulum

Bu bölüm, projenin sıfırdan nasıl kurulacağını anlatır.

### 6.1 Gereksinimler

- Python 3.12
- Git
- Docker Desktop
- GitHub hesabı
- Render hesabı (GitHub hesabıyla oluşturulabilir)

### 6.2 Proje yapısı

```
CI-CD_hatti_kurulumu/
├── .github/
│   └── workflows/
│       └── ci-cd.yml        # CI/CD hattı tanımı
├── app/
│   ├── __init__.py
│   └── main.py              # Flask uygulaması
├── docs/
│   └── mimari.png           # Mimari diyagram ve ekran görüntüleri
├── tests/
│   └── test_main.py         # pytest testleri
├── .gitignore
├── Dockerfile
├── pytest.ini
├── requirements.txt
└── README.md
```

### 6.3 Yerel ortamda çalıştırma

```bash
git clone https://github.com/aatesoglu/CI-CD_hatti_kurulumu.git
cd CI-CD_hatti_kurulumu
pip install -r requirements.txt
pytest -v
```

Testlerin tamamı `PASSED` olarak görünmelidir.

### 6.4 Docker ile çalıştırma

Docker Desktop açıkken proje klasöründe:

```bash
docker build -t cicd-app .
docker run -p 8000:8000 cicd-app
```

Tarayıcıda `http://localhost:8000/health` adresi açıldığında `{"status": "ok"}` cevabı görülmelidir. Konteyner `Ctrl + C` ile durdurulur.

### 6.5 Render kurulumu

1. render.com üzerinde GitHub hesabıyla oturum açılır.
2. **New → Web Service** seçilir ve GitHub deposu bağlanır. Depo listede görünmüyorsa Render GitHub uygulaması, depo sahibinin hesabına **Only select repositories** seçeneğiyle kurulur.
3. Ayarlar: **Language:** Docker, **Branch:** main, **Region:** Frankfurt, **Instance Type:** Free, **Health Check Path:** `/health`.
4. **Auto-Deploy** ayarı **Off** yapılır. Bu adım zorunludur; dağıtımı yalnızca pipeline tetiklemelidir.
5. Servis oluşturulduktan sonra **Settings → Build & Deploy → Deploy Hook** adresi kopyalanır.

### 6.6 GitHub Secrets ayarı

GitHub'da depo sayfasında **Settings → Secrets and variables → Actions → New repository secret** yolu izlenir:

- **Name:** `RENDER_DEPLOY_HOOK`
- **Secret:** Render'dan kopyalanan Deploy Hook adresi

Bu ayardan sonra `main` dalına yapılan her gönderim hattı otomatik olarak çalıştırır.

---

## 7. Sonuçlar

### 7.1 Yerel Docker testi

Uygulama buluta gönderilmeden önce yerel ortamda Docker konteyneri içinde çalıştırılmış ve `/health` adresinin doğru cevap verdiği doğrulanmıştır.

### 7.2 Başarılı pipeline

`main` dalına yapılan gönderimde üç aşamanın da başarıyla tamamlandığı, deploy aşamasındaki smoke testin canlı uygulamadan `ok` cevabı alarak "Smoke test basarili" mesajıyla sonlandığı görülmektedir (bkz. Şekil 4).

Uygulama Render üzerinde yayındadır: https://ci-cd-hatti-kurulumu.onrender.com/health

### 7.3 Başarısız testin dağıtımı durdurması

Projenin temel beklenen çıktısı olan bu senaryoda kod bilinçli olarak bozulmuştur: `/health` uç noktasının döndürdüğü `"ok"` değeri `"bozuk"` olarak değiştirilmiş ve `"Hatali kod: test basarisiz olmali"` mesajıyla `main` dalına gönderilmiştir.

Sonuçlar şöyledir (bkz. Şekil 2 ve Şekil 3):

- **test** aşaması başarısız oldu: `test_health` testi `{"status": "ok"}` beklerken `{"status": "bozuk"}` cevabı aldı.
- **build** ve **deploy** aşamaları **"This job was skipped"** mesajıyla atlandı.
- Render'a dağıtım isteği gönderilmedi; olay kaydında yeni bir dağıtım oluşmadı.
- Canlı uygulama, önceki doğru sürümüyle çalışmaya devam etti ve `/health` adresi `{"status": "ok"}` cevabını vermeyi sürdürdü.

Hata düzeltilip yeniden gönderildiğinde hat tekrar başarıyla tamamlanmış ve yeni sürüm yayına alınmıştır. Bu deney, hattın hatalı kodu kullanıcıya ulaşmadan durdurduğunu göstermektedir.

---

## 8. Maliyet Analizi ve Harcama Özeti

### 8.1 Harcama özeti

Proje tamamen ücretsiz planlar üzerinde çalıştırılmış ve **toplam harcama 0 TL / 0 USD** olmuştur. Kurulum sırasında hiçbir platformda kredi kartı tanımlanmamıştır.

| Servis                 | Kullanılan plan                     | Ücretsiz kullanım hakkı                                                             | Projedeki kullanım | Maliyet   |
| ---------------------- | ----------------------------------- | ----------------------------------------------------------------------------------- | ------------------ | --------- |
| Render Web Service     | Hobby çalışma alanı + Free instance | Aylık 750 ücretsiz instance saati                                                   | _… saat_           | 0 USD     |
| GitHub Actions         | GitHub Free                         | Public depolarda standart runner'lar ücretsiz; private depolarda aylık 2.000 dakika | _… dakika_         | 0 USD     |
| GitHub depo ve Secrets | GitHub Free                         | Ücretsiz                                                                            | —                  | 0 USD     |
| **Toplam**             |                                     |                                                                                     |                    | **0 USD** |

### 8.2 Ücretsiz planların koşulları

Render, her çalışma alanına aylık 750 ücretsiz instance saati verir. Ücretsiz bir web servisi yalnızca çalıştığı sürece bu saatten harcar; uyku modundaki servis harcamaz. Saatlerin tamamı biterse Render ücretsiz servisleri ay sonuna kadar askıya alır ve hak her ayın başında yenilenir. Tek bir servis kesintisiz çalışsa bile bir ay yaklaşık 720 saat sürdüğü için bu proje sınırın altında kalmaktadır. Ücretsiz servisler 15 dakika istek almadığında uyku moduna geçer.

GitHub Actions, public depolarda GitHub'ın standart runner'larıyla ücretsizdir. Private depolarda ise GitHub Free planı aylık 2.000 dakika ücretsiz kullanım hakkı sunar. Bu projede bir pipeline çalıştırması birkaç dakika sürdüğünden, depo private olsa bile ayda yüzlerce çalıştırma bu sınırın içinde kalır.

### 8.3 Gerçek bir projede tahmini maliyet

Ücretsiz plandaki uyku modu ve sınırlı kaynaklar, gerçek kullanıcıları olan bir servis için uygun değildir. Aynı mimarinin üretim ortamında kesintisiz çalıştırılması durumunda tahmini aylık maliyet şöyle olur:

| Kalem                                                 | Tahmini aylık maliyet   |
| ----------------------------------------------------- | ----------------------- |
| Render Starter instance (sürekli açık, uyku modu yok) | 7 USD                   |
| Render çalışma alanı planı (Hobby)                    | 0 USD                   |
| GitHub Actions (public depo)                          | 0 USD                   |
| **Toplam**                                            | **yaklaşık 7 USD / ay** |

_Fiyatlar Ekim 2026 itibarıyla Render ve GitHub'ın yayımladığı fiyat bilgilerine dayanmaktadır ve değişebilir._

Bu karşılaştırma, CI/CD hattının kendisinin pratikte maliyet oluşturmadığını; asıl maliyetin uygulamanın çalıştığı bulut kaynağından geldiğini göstermektedir. Ayrıca hat, testleri geçemeyen kod için build ve deploy aşamalarını hiç çalıştırmadığından gereksiz bulut kaynağı tüketimini de önlemektedir.

---

## 9. Yapay Zekâ Kullanım Beyanı

Bu projede yapay zekâ aracı olarak **Claude (Anthropic)** kullanılmıştır. Kullanım alanları şunlardır:

- **Proje planlama:** Ödev gereksinimlerine göre adım adım proje planının çıkarılması ve teknoloji seçimi (GitHub Actions, Docker, bulut platformu) konusunda öneriler.
- **Hata ayıklama ve platform seçimi:** Azure for Students kaydında yaşanan erişim sorununun yorumlanması ve alternatif olarak Render'ın önerilmesi; Docker build hatası, GitHub Secrets isim hatası ve Render depo erişimi gibi kurulum sorunlarının çözümünde rehberlik.
- **Yapılandırma dosyaları:** Dockerfile ve smoke test adımı dahil `.github/workflows/ci-cd.yml` pipeline dosyasının ilk taslaklarının hazırlanması ve açıklanması.
- **Mimari diyagram:** Mermaid diyagram kodunun hazırlanması.
- **Rapor:** Bu README raporunun bölüm yapısının ve ilk taslağının oluşturulması.

---

## Ek: Bulut Konsolu Ekran Görüntüleri

**Şekil 1 – GitHub Actions çalıştırma listesi:** İlk pipeline çalıştırması (#1) başarıyla tamamlanmış, hatalı kodun gönderildiği çalıştırma (#2) ise başlamış durumdadır.

![GitHub Actions çalıştırma listesi](docs/workflow.png)

**Şekil 2 – Yerel pytest çıktısı:** `/health` cevabı `"bozuk"` yapıldığında `test_health` testinin `FAILED` olarak yakalandığı, diğer 7 testin ise geçtiği görülmektedir.

![Yerel pytest çıktısı](docs/terminal.png)

**Şekil 3 – Başarısız pipeline (#2):** `test` aşaması başarısız olduğu için `build` ve `deploy` aşamaları atlanmış, Render'a dağıtım isteği gönderilmemiştir.

![Başarısız pipeline çalıştırması](docs/deneme2.png)

**Şekil 4 – Başarılı pipeline (#3):** Hata düzeltildikten sonra `test`, `build` ve `deploy` aşamalarının üçü de başarıyla tamamlanmış ve yeni sürüm yayına alınmıştır.

![Başarılı pipeline çalıştırması](docs/deneme1.png)

**Şekil 5 – Canlı uygulama:** Render üzerinde yayındaki uygulamanın `/health` adresi `{"status": "ok"}` cevabını vermektedir.

![Canlı uygulamanın /health cevabı](docs/response.png)
