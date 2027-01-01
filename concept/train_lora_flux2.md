# Trenowanie własnej LoRA postaci dla FLUX.2 Klein 9B Base

Poniżej odszkodowana (odczytana i uporządkowana) wersja tekstu.

---

## 0. Najpierw rozstrzygnij, który model faktycznie trenujesz

Identyfikatory modeli FLUX.2 Klein różnią się między wariantami **w jednej literze**, i właśnie w tym miejscu najczęściej dochodzi do pomyłki:

| Cecha | FLUX.2 Klein 4B | FLUX.2 Klein 9B |
|---|---|---|
| Identyfikator na Hugging Face | `black-forest-labs/FLUX.2-klein-base-4B` | `black-forest-labs/FLUX.2-klein-base-9B` |
| Klucz architektury (AI Toolkit) | `flux2_klein_4b` | `flux2_klein_9b` |
| Text encoder | Qwen3-4B | Qwen3-8B |

Różnice są zdefiniowane bezpośrednio w implementacji AI Toolkit — ta sama nazwa architektury jest kluczem konfiguracyjnym, a nie luźną etykietą. Therefore sprawdzenie jednego pola `arch` rozstrzyga sprawę.

---

## 1. Jak upewnić się, że AI Toolkit trenuje FLUX.2 Klein 9B Base?

Najważniejsze są dwa ustawienia:

| Parametr | Prawidłowa wartość |
|---|---|
| `model.arch` | `flux2_klein_9b` |
| `model.name_or_path` | `black-forest-labs/FLUX.2-klein-base-9B` |

### Krok 1. Wybierz model w AI Toolkit
W interfejsie tworzenia nowego zadania:
1. Otwórz **New Training Job**.
2. Wybierz trening **LoRA**.
3. W sekcji **Model** wybierz `FLUX.2-klein-base-9B`.
4. Sprawdź pole **Name or Path**.
5. Upewnij się, że nie wskazuje modelu 4B ani wersji **Distilled**.

- Prawidłowy identyfikator: `black-forest-labs/FLUX.2-klein-base-9B`
- Nieprawidłowy dla Twojego zadania: `black-forest-labs/FLUX.2-klein-base-4B`

### Krok 2. Zweryfikuj konfigurację YAML

```yaml
model:
  arch: flux2_klein_9b
  name_or_path: black-forest-labs/FLUX.2-klein-base-9B
```

To fragment konfiguracji pokazujący wymagane wartości, a nie kompletny plik treningowy. W zależności od wersji AI Toolkit konfiguracja może być generowana przez interfejs.

### Krok 3. Sprawdź logi uruchomienia
W logach powinieneś znaleźć informacje odpowiadające:
- `flux2_klein_9b`
- `FLUX.2-klein-base-9B`
- `Qwen3-8B` (text encoder)

**Jeżeli zobaczysz `Qwen3-4B` albo `flux2_klein_4b` — zatrzymaj trening i sprawdź konfigurację.**

---

## 2. Jak sprawdzić wygenerowany plik .safetensors?

Po zakończeniu treningu możesz zweryfikować jego strukturę:

```bash
pip install safetensors
```

```python
from safetensors import safe_open

path = "character_01.safetensors"
with safe_open(path, framework="pt", device="cpu") as f:
    print("Metadata:", f.metadata())
    keys = list(f.keys())
    print("Number of tensors:", len(keys))
    for key in keys[:20]:
        print(key)
```

Pozwala to sprawdzić:
- czy plik jest poprawnym plikiem SafeTensors,
- jakie zawiera tensory,
- czy ma metadane identyfikujące model treningowy.

> **Ważne:** metadane nie zawsze zawierają nazwę bazowego checkpointu. Sam plik `.safetensors` nie jest wystarczającym dowodem, że trenowano model 9B.

Najbardziej wiarygodna weryfikacja to kombinasi四个 źródeł: **konfiguracja zadania**, **logi jadowania modelu**, **metadane LoRA** (jeśli są dostępne) oraz **test LoRA na właściwym modelu 9B Base**. Konfigurację YAML warto zachować razem z wytrenowaną LoRA.

---

## 3. Architektura całego procesu

Podziel workflow na trzy etapy:

| Etap | Narzędzie | Rezultat |
|---|---|---|
| A. Przygotowanie zdjęć | FLUX.2 Klein Image Edit | Dataset postaci |
| B. Trenowanie | Ostris AI Toolkit | `character_01.safetensors` |
| C. Generowanie scen | ComfyUI + LoRA | Ta sama postać w różnych pozach |

**Istotne ograniczenie:** jeżeli masz tylko jedno zdjęcie, LoRA nie pozna rzeczywistej geometrii twarzy z innych stron. Wygenerowane profile i widoki 3/4 będą interpretacją modelu. Dlatego przed trenowaniem trzeba starannie wybrać obrazy, które przedstawiają możliwie spójną postać.

---

## 4. Przygotowanie datasetu

Na podstawie oryginalnego portretu wygeneruj około **15–25 obrazów**. Proponowany zestaw:

| Rodzaj ujęcia | Liczba |
|---|---|
| Portret frontalny | 4 |
| Twarz pod kątem 3/4 | 5 |
| Lewy i prawy profil | 4 |
| Górna połowa ciała | 4 |
| Cała sylwetka | 3 |
| **Razem** | **20** |

Nie twórz 20 niemal identycznych zdjęć. **Zmieniaj** kąt kamery, oświetlenie, tło i ubranie — **zachowuj** natomiast te same charakterystyczne rysy twarzy.

Odrzuć obrazy, w których:
- zmienia się kształt nosa lub szczęki,
- oczy mają inne proporcje,
- postać wygląda wyraźnie młodziej lub starzej,
- pojawiają się deformacje twarzy.

Jeżeli masz tylko 8–10 naprawdę dobrych zdjęć, lepiej rozpocząć od nich niż dodawać błędne referencje.

Proponowana struktura katalogu:

```
characters/
  character_01/
    master/          # wzorce tożsamości
    train/           # obrazy treningowe + odpowiadające im .txt
      001.png
      002.png
    validation/      # obrazy kontrolne, niewchodzące w trening
```

---

## 5. Captioning: JoyCaption zamiast WD14

Do przygotowania opisów treningowych wybrałbym **JoyCaption Beta One**, ale z ręczną korektą. Nie potrzebujesz bardzo długich opisów.

Nie potrzebujesz też WD14 — to tagger do anime/booru-style opisów. JoyCaption generuje opisy w języku naturalnym, które są odpowiednim nośnikiem informacji dla datasetów LoRA modeli FLUX. Możesz wykorzystać oficjalne rozszerzenie autora: [fpgaminer/ComfyUI-JoyCaption](https://github.com/fpgaminer/joycaption).

Proponowane ustawienia startowe węzła:

| Ustawienie | Wartość |
|---|---|
| Model | JoyCaption Beta One |
| Caption Length | 30–60 słów |
| Temperature | 0.6 |
| Max New Tokens | 256 |
| Format | Natural language |
| Output | TXT |

### Jak powinny wyglądać opisy treningowe?

Załóżmy, że masz trzy zdjęcia tej samej postaci.

**Zdjęcie 1 — portret frontalny.** JoyCaption może wygenerować:
> *A young woman with dark brown hair and brown eyes, looking directly at the camera. She is wearing a black jacket. Soft studio lighting and a neutral background.*

Do treningu LoRA postaci zmodyfikowałbym opis na:
> *A photo of mrxchar01 person, front-facing close-up portrait, wearing a black jacket, neutral expression, soft studio lighting, plain background.*

**Zdjęcie 2 — profil:**
> *A photo of mrxchar01 person, left side-profile portrait, neutral expression, natural daylight, outdoor background.*

**Zdjęcie 3 — cała sylwetka:**
> *A full-body photograph of mrxchar01 person, standing upright, wearing casual clothing, arms resting naturally at the sides, outdoor environment, natural daylight.*

Zwróć uwagę, że **nie powtarzam** szczegółowego opisu nosa, oczu i szczęki. Chcemy, żeby LoRA powiązała charakterystyczny wygląd postaci z identyfikatorem `mrxchar01`, natomiast ubranie, poza i otoczenie pozostały zmienne.

**Zasada captioningu:** opisuj w tekście tylko to, co ma być zmienne (ubranie, poza, tło, oświetlenie, kadr). Cechy tożsamości zostaw pod trigger wordem — mają zostać wyuczone przez LoRA. To jedna ze stosowanych strategii captioningu dla LoRA postaci.

### JoyCaption czy Qwen2.5-VL?

| Kryterium | JoyCaption Beta One | Qwen2.5-VL |
|---|---|---|
| Automatyczne opisy zdjęć | Bardzo dobry | Bardzo dobry, ale wymaga odpowiedniego promptu |
| Kontrola formatu opisu | Ograniczona | Duża |
| Przygotowanie 20 zdjęć | Wystarczający | Wystarczający, ale wymaga ręcznej korekty |

Moim zdaniem **nie warto zaczynać od Qwen2.5-VL**. Wracałbym do niego tylko wtedy, gdy Want automatycznie wymuszać określoną strukturę opisu — np. osobne pola dla pozy, ubrania, oświetlenia i tła. Do pierwszego treningu JoyCaption będzie prostszy.

---

## 6. Workflow automatycznego captioningu w ComfyUI

Przygotuj osobny workflow:

**Load Image → JoyCaption Beta One → korekta opisu → zapis TXT**

Dla każdego obrazu:
1. Wczytaj zdjęcie.
2. Wygeneruj opis przez JoyCaption.
3. Usuń niepotrzebne informacje o stałych cechach twarzy.
4. Dodaj `mrxchar01 person`.
5. Zapisz opis pod nazwą odpowiadającą obrazowi.

Przykładowa struktura zbioru:

```
dataset/
  001.png      001.txt
  002.png      002.txt
  003.png      003.txt
```

Będziesz potrzebował węzła zapisu tekstu lub osobnego, krótkiego skryptu — sam JoyCaption zwraca opis, ale nie zastępuje zapisu plików `.txt` w układzie wymaganym przez AI Toolkit.

Przykładowe treści plików:

`001.txt`
> *photo of mrxchar01 person, front-facing portrait, neutral expression, soft studio lighting, dark background*

`002.txt`
> *photo of mrxchar01 person, three-quarter facial view, wearing a dark jacket, outdoor environment, natural daylight*

---

## 7. Trenowanie LoRA w Ostris AI Toolkit

Polecam [ostris/ai-toolkit](https://github.com/ostris/ai-toolkit) — narzędzie obsługuje trening FLUX.2 Klein Base. NVIDIA udostępnia również instrukcję trenowania LoRA z AI Toolkit i wykorzystania jej później w ComfyUI.

Konfiguracja pierwszego eksperymentu:

| Parametr | Wartość startowa |
|---|---|
| Model | FLUX.2 Klein 9B Base |
| Training type | LoRA |
| Trigger word | `mrxchar01` |
| Resolution | 1024 |
| Batch size | 1 |
| LoRA rank | 16 |
| Learning rate | 1e-4 (0.0001) |
| Optimizer | AdamW8bit |
| Training steps | 1000 |
| Save checkpoint | co 200 kroków |
| Caption dropout | 0 dla pierwszego eksperymentu |

To ustawienia do pierwszego eksperymentu, nie gwarantowane optimum. Rank 16, learning rate 1e-4 i rozdzielczość 1024 są również proponowane jako punkty startowe w przewodniku treningowym dla 9B Base.

Przy 20 zdjęciach, batch size 1 i 1000 krokach każde zdjęcie zostanie wykorzystane średnio około **50 razy**, zakładając równomierne próbkowanie i brak dodatkowych powtórzeń datasetu.

**Zapisuj checkpointy co 200 kroków i porównuj ich rezultaty. Nie zakładaj, że ostatni checkpoint będzie najlepszy.**

### Wymagania sprzętowe

Oficjalna dokumentacja BFL podaje dla treningu 9B Base orientacyjnie:
- **22 GB VRAM**
- **64 GB RAM**

Dostępne są techniki offloadingu, ale zwiększają czas treningu. Ponieważ wcześniej wspomniałeś o RTX PRO 4000 Blackwell, sprawdź rzeczywistą ilość VRAM:

```bash
nvidia-smi --query-gpu=name,memory.total --format=csv
```

Jeśli masz wariant 24 GB, warto najpierw spróbować 9B Base z optymalizacją pamięci. Przy mniejszej pamięci rozważyłbym 4B Base albo trening w chmurze.

---

## 8. Workflow ComfyUI: FLUX.2 Klein + Character LoRA

Po treningu otrzymujesz plik, np. `character_01.safetensors`.

1. Skopiuj go do `ComfyUI/models/loras/`.
2. Uruchom ponownie ComfyUI lub odśwież listę modeli.
3. Dodaj węzeł **Load LoRA** do istniejącego workflow.

Połączenia:
- `Load Diffusion Model` → `Load LoRA` (wejście `model`),
- `Load LoRA` (wyjście `MODEL`) → wejście modelu w dotychczasowej ścieżce samplera.

Pozostałe połączenia Image Edit pozostaw bez zmian. Jeśli workflow wykorzystuje `ModelSamplingFlux`, podłącz LoRA **przed** tym węzłem. Jeśli korzystasz z innego mechanizmu konfiguracji modelu, zachowaj jego kolejność.

Ustawienia węzła:

| Parametr | Wartość |
|---|---|
| `lora_name` | `character_01.safetensors` |
| `strength_model` | 0.8 |
| `strength_clip` | 0 |

To wartości startowe. W zależności od formatu wyeksportowanej LoRA może być potrzebny inny loader. NVIDIA potwierdza możliwość wykorzystania wytrenowanych adapterów FLUX.2 Klein w workflow ComfyUI.

### Test siły LoRA

Wygeneruj ten sam obraz przy różnych wartościach `strength`, zachowując **ten sam seed, prompt i ustawienia samplera**:

| Strength | Cel testu |
|---|---|
| 0.6 | Słabsze działanie LoRA, większa swoboda generowania |
| 0.8 | Punkt startowy |
| 1.0 | Silniejsze działanie LoRA |
| 1.2 | Sprawdzenie, czy pojawia się przeuczenie lub artefakty |

Wybierz ustawienie zapewniające najlepszy kompromis między podobieństwem twarzy a swobodą pozy.

---

## 9. Prompt z LoRA

Teraz możesz generować postać bez konieczności opisywania wszystkich jej cech:

```
A cinematic photorealistic photograph of mrxchar01 person. The character is sitting at
an old wooden desk, reading an ancient manuscript. Three-quarter camera angle.
Natural seated posture. Warm candlelight. Medieval library interior. Detailed facial features.
Realistic skin texture. Professional cinematic photography.
```

Efekt: większa swoboda generowania, bo tożsamość nie jest już przenoszona opisem, lecz wagami adaptera.

---

## 10. Najlepszy wariant: LoRA + Multi-Reference

Nie musisz wybierać wyłącznie jednej metody. Dla najważniejszych scen proponuję połączyć:

- **LoRA** — utrzymuje wyuczoną tożsamość postaci,
- **Reference Image** — dostarcza dodatkowych informacji o twarzy lub sylwetce,
- **Prompt** — określa scenę, pozę i mimikę.

Przeprowadź jednak **trzy osobne testy**:
1. Sama LoRA.
2. Sam Multi-Reference.
3. LoRA + Multi-Reference.

Połączenie obu technik nie zawsze będzie lepsze — zbyt silne warunkowanie może utrudniać zmianę pozy lub powodować kopiowanie kompozycji z referencji.

---

## 11. Kiedy uznać LoRA za gotową?

Przygotuj pięć scen testowych:
1. Portret frontalny.
2. Profil.
3. Postać siedząca.
4. Postać idąca.
5. Postać w innym ubraniu i oświetleniu.

Porównaj je z oryginalnym portretem.

- Jeżeli LoRA zachowuje twarz tylko przy frontalnych portretach, ale zmienia ją w profilu, problem prawdopodobnie leży w **jakości lub różnorodności datasetu**.
- Jeżeli wszystkie obrazy przypominają zdjęcia treningowe i trudno uzyskać zmianę ubrania, pozy czy tła, możliwe jest **przeuczenie**. W takim przypadku najpierw przetestuj wcześniejszy checkpoint, a dopiero potem zmniejsz rank lub liczbę kroków.

Pamiętaj o rozdziale wagi: obraz应当 zmieniać się (ubranie, pozycja, oświetlenie), a cechy tożsamości — nie. Stałe cechy tożsamości powinny zostać wyuczone przez LoRA.

---

## 12. Moja rekomendacja

Dla Twojego workflow proponuję następujący łańcuch:

**FLUX.2 Klein 9B Base → 20 obrazów postaci → JoyCaption Beta One → ręczna korekta TXT → Ostris AI Toolkit → Character LoRA → ComfyUI**

Przed uruchomieniem treningu sprawdź trzy rzeczy:
- `model.arch = flux2_klein_9b`
- `model.name_or_path = black-forest-labs/FLUX.2-klein-base-9B`
- wszystkie captiony zawierają ten sam identyfikator `mrxchar01`

**Najważniejsze:** JoyCaption jest wystarczający do opisywania obrazów, ale nie naprawi niespójnego datasetu. Jeśli wygenerowane profile przedstawiają twarz o innych proporcjach niż oryginał, trening LoRA może utrwalić te różnice.

Jeżeli Multi-Reference nie zapewni wystarczającej spójności twarzy, proponuję trenowanie osobnej LoRA dla każdej głównej postaci, a następnie wykorzystanie jej w ComfyUI. FLUX.2 Klein 9B Base jest odpowiednim modelem do tego zadania — Black Forest Labs wskazuje trenowanie LoRA i utrzymanie spójności postaci jako jego zastosowania docelowe.

---

### Uwaga redakcyjna
