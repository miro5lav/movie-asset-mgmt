# Workflow do filmów AI: audio-first, spójne postacie, montaż w Kdenlive

Poniżej odszkodowana (odczytana i uporządkowana) wersja tekstu.

---

## 1. Jak wygląda profesjonalny workflow?

Proponuję następującą kolejność:

| Etap | Zadanie | Narzędzie |
|---|---|---|
| 1 | Historia, dialogi, podział na sceny | dokument tekstowy |
| 2 | TTS: narrator i dialogi | Audacity |
| 3 | Obróbka głosów: usunięcie zakłóceń | Audacity |
| 4 | Wstępny montaż audio: rozmieszczenie dialogów w czasie | Kdenlive |
| 5 | Obrazy postaci: spójne postacie i kadry | Qwen-Image Edit / FLUX.2 |
| 6 | Animacje: generowanie klipów | LTX-2.5 |
| 7 | Montaż wideo | Kdenlive |
| 8 | Muzyka i efekty: atmosfera, przejścia, dźwięki | Kdenlive |
| 9 | Finalny miks i eksport | Kdenlive |

Podejście to nazywa się często **audio-first editing**. Jest szczególnie przydatne w filmach z narracją — dialog wyznacza rytm kadru, a nie odwrotnie.

---

## 2. Jak zorganizować ścieżki w Kdenlive?

Dla Twojego projektu proponuję **3 ścieżki wideo i 5 ścieżek audio**:

| Ścieżka | Zawartość |
|---|---|
| V3 | Napisy, efekty wizualne |
| V2 | Dodatkowe ujęcia i przebitki |
| V1 | Główne klipy LTX-2.5 |
| A1 | Narrator |
| A2 | Dialogi |
| A3 | Dodatkowe głosy |
| A4 | Muzyka |
| A5 | Efekty dźwiękowe (SFX) |

Kdenlive pozwala regulować głośność każdej ścieżki osobno. **Ważne: nie łącz wszystkich dialogów i muzyki w jedną ścieżkę na początku.** Zachowaj osobne ścieżki — dzięki temu możesz poprawić jeden dialog bez ponownego generowania całego klipu.

---

## 3. Rozmieszczenie dialogów w czasie

Najpierw montujesz audio. Załóżmy, że historia zaczyna się następująco:

> **Narrator:** Od ponad trzystu lat nikt nie przekroczył progu starego klasztoru.
> **Mnich:** Niektóre tajemnice powinny pozostać zapomniane.
> **Podróżniczka:** A jeśli to prawda? Skoro są, to musimy je odkryć.

Jak to zrobić?

1. Wygeneruj osobny plik FLAC lub WAV dla każdej wypowiedzi.
2. Popraw każdy plik w Audacity (redukcja szumu, normalizacja).
3. Zaimportuj pliki do Kdenlive.
4. Umieść narratora na A1.
5. Umieść dialogi na A2 i A3.
6. Dodaj naturalne pauzy (300–500 ms) między wypowiedziami.

Przykładowy harmonogram pierwszych 30 sekund:

| Czas | Audio | Obraz |
|---|---|---|
| 00:00–00:08 | Narrator | Kamera zbliża się do bramy |
| 00:08–00:15 | Mnich mówi | Zbliżenie na mnicha |
| 00:15–00:22 | Podróżniczka odpowiada | Ujęcie podróżniczki |
| 00:22–00:30 | Cisza, muzyka i wiatr | Plan ogólny / przebitka |

Zwróć uwagę, że **nie każda scena wymaga dialogu**. Cisza, muzyka i dźwięki otoczenia są również częścią opowieści.

---

## 4. Jak dodać muzykę, żeby nie zagłuszała dialogów?

To jeden z najważniejszych elementów montażu. Polecam technikę **audio ducking**, czyli automatyczne lub ręczne ściszanie muzyki podczas wypowiedzi.

Przykład:
1. Muzyka gra normalnie, gdy nikt nie mówi.
2. Narrator zaczyna mówić.
3. Muzyka zostaje stopniowo ściszona.
4. Narrator kończy.
5. Muzyka wraca do poprzedniego poziomu.

Jak wykonać to ręcznie w Kdenlive?
1. Umieść muzykę na ścieżce A4.
2. Podziel klip muzyczny w miejscach, gdzie wchodzą dialogi.
3. Otwórz panel **Effects**.
4. Dodaj efekt **Volume (keyframable)**.
5. Ustaw punkty kluczowe przed dialogiem i po nim, sterując głośnością muzyki w czasie wypowiedzi.

Efekt *Volume (keyframable)* pozwala sterować głośnością za pomocą punktów kluczowych wyrażonych w decybelach. Przykładowe ustawienia startowe:

| Element | Orientacyjna regulacja |
|---|---|
| Muzyka bez dialogu | 0 dB (poziom oryginalny) |
| Muzyka podczas dialogu | −12 do −24 dB względem oryginału |
| Czas ściszania | 300–500 ms |
| Czas powrotu | 500–1000 ms |

To wartości startowe dla regulacji gain, a nie uniwersalne poziomy docelowe. Ostateczny balans zależy od nagrania i materiału.

**Najważniejsza zasada: słowa muszą pozostać wyraźne nawet przy słuchaniu na głośniku telefonu.**

---

## 5. Czy jeden podkład wystarczy na 5 minut?

Raczej nie polecałbym jednego, niezmiennego podkładu. Dla historii o tajemnicy i duchowości zastosowałbym **trzy motywy muzyczne**:

| Czas | Muzyka | Funkcja |
|---|---|---|
| 00:00–01:30 | Ambient, tajemniczy | Budowanie atmosfery |
| 01:30–03:30 | Napięcie, niski dron | Rozwijanie konfliktu |
| 03:30–05:00 | Emocjonalna, refleksyjna | Kulminacja i zakończenie |

Chodzi o to, że muzyka musi zmieniać się dokładnie w tych momentach — powinna reagować na wydarzenia w scenariuszu.

Do tego dodaj efekty dźwiękowe: kroki na kamiennej posadzce, skrzypienie drzwi, szelest kartek, wiatr, dzwon klasztorny. Dzięki temu film będzie przypominał opowieść filmową, a nie pokaz obrazów z podkładem muzycznym.

---

## 6. Co z synchronizacją ruchu ust z dialogiem?

Tu pojawia się najważniejsze ograniczenie. Jeżeli wygenerujesz w LTX-2.5 klip z mówiącą postacią, a głos wygenerujesz niezależnie, ruch ust może nie pasować do wypowiedzi. Masz trzy możliwości:

**A. Narrator poza kadrem** — najprostsze rozwiązanie. Postać wykonuje czynności, a narrator opowiada historię. Nie potrzebujesz synchronizacji.

**B. Dialogi z przebitkami** — postać mówi, ale kamera pokazuje np. jej dłonie, reakcję rozmówcy, otwieraną księgę, okno, pochylającą się postać. To bardzo praktyczna technika montażowa.

**C. Lip-sync** — jeżeli chcesz pokazywać twarz mówiącej postaci, potrzebujesz workflow synchronizującego ruch ust z dźwiękiem. W takim przypadku warto sprawdzić, czy Twój konkretny workflow obsługuje generowanie audio-wideo sterowane dialogiem. Jeśli nie, konieczny będzie dodatkowy etap synchronizacji.

Nie zakładaj, że samo wpisanie dialogu w prompt zapewni dokładny lip-sync.

---

## 7. Jak dopasować 38 klipów do 5 minut?

Nie wszystkie klipy muszą mieć osiem sekund. Przykładowy podział:

| Rodzaj ujęcia | Liczba | Średnia długość | Łącznie |
|---|---|---|---|
| Akcja i interakcje | 18 | 7 s | 126 s |
| Ujęcia establishingu / akcja | 8 | 10 s | 80 s |
| Kulminacja | 8 | 8 s | 64 s |
| Ujęcia przejściowe / detale | 4 | 7,5 s | 30 s |
| **Razem** | **38** | — | **300 s** |

W praktyce możesz potrzebować dodatkowych ujęć, ponieważ nie każdy wygenerowany klip będzie się nadawał do wykorzystania. Niektóre fragmenty można skrócić, a spokojne ujęcia wydłużyć.

---

## 8. Jak sprawdzić końcową głośność?

Ponieważ pracowałeś już z Audacity i normalizacją LUFS, proponuję wykorzystać te same narzędzia do masterowania finalnego pliku. Dla filmu internetowego przyjąłbym na początek:

- **−16 LUFS integrated** jako roboczy cel głośności całości,
- **−1 dBTP** jako maksymalny true peak,
- dialogi zawsze wyraźniejsze od muzyki.

---

## 9. Najlepsza strategia: Character Library

Dla każdej historii tworzysz bibliotekę postaci. Przykładowo historia „ostatniego mnicha starego klasztoru" ma trzech bohaterów:

| ID | Postać | Materiały referencyjne |
|---|---|---|
| CHAR_001 | Starszy mnich | Twarz, sylwetka, strój |
| CHAR_002 | Młoda podróżniczka | Twarz, sylwetka, strój |
| CHAR_003 | Tajemniczy nieznajomy | Twarz, sylwetka, strój |

Każda postać otrzymuje własny zestaw obrazów: portret twarzy z przodu, profil, ujęcie 3/4, pełna sylwetka, strój i charakterystyczne detale.

Struktura katalogu:

```
Story_001/
  Characters/
    CHAR_001/
      front.png
      profile.png
      three_quarter.png
      full_body.png
      process_notes.txt
```

Nie musisz trenować LoRA dla każdej postaci. Możesz wykorzystywać te obrazy jako referencje podczas generowania kolejnych scen.

---

## 10. Który model wybrać?

Dla Twojego zastosowania zmieniłbym wcześniejszą rekomendację:

| Model | Zalety | Wady |
|---|---|---|
| Qwen-Image Edit | Edycja istniejących postaci i scen na podstawie referencji; szybkie warianty | Brak gwarancji idealnej tożsamości |
| FLUX.2 Klein + RefControl | Kontrola pozy i wyglądu | Zależność od jakości referencji |
| FLUX.1 Dev + własna LoRA | Stabilność wytrenowanych postaci | Czasochłonny trening każdej nowej postaci |
| LTX-2.5 | Animacja, utrzymanie tożsamości podczas ruchu | Wymaga gotowych, spójnych klatek wejściowych |

**Mój wybór: Qwen-Image Edit + LTX-2.5.** Dlaczego? Ponieważ w każdej nowej historii zmieniasz obsadę, a trenowanie osobnych LoRA zajmowałoby dużo czasu. Qwen-Image Edit pozwala wykorzystać istniejący obraz i przygotować jego kolejne warianty. Nie gwarantuje jednak idealnej tożsamości — w trudnych scenach nadal może być potrzebna korekta obrazu lub dodatkowe sterowanie pozą.

---

## 11. Proponowany pipeline produkcyjny

**Krok 1. Character Design** — generujesz postać wzorcową. Przykładowy prompt:

```
Photorealistic cinematic character portrait of a 65-year-old monk, long grey beard,
deep-set brown eyes, distinctive scar above the left eyebrow, wearing a dark brown
medieval robe. Neutral expression, plain background, studio lighting, realistic skin texture.
```

Zapisujesz: `CHAR_001_MASTER.png`. To Twój wzorzec tożsamości.

**Krok 2. Pierwsza klatka sceny** — łączysz obraz referencyjny z promptem. Przykład:

```
Use the provided character reference as the identity source. Preserve all facial features,
beard, hairstyle, scar and clothing. Place the character inside a medieval monastery library,
standing beside a wooden desk, holding an ancient manuscript. Vertical cinematic composition,
9:16, medium shot, candlelight, hands visible.
```

Generujesz `SCENE_001_FIRST.png`.

**Krok 3. Ostatnia klatka sceny** — na podstawie tej samej postaci i istniejącego kadru generujesz `SCENE_001_LAST.png`. Nie polegaj wyłącznie na tekście opisującym postać: w każdym ujęciu przekazuj obraz referencyjny.

**Krok 4. Animacja w LTX-2.5** — wykorzystujesz:
- First Frame: `SCENE_001_FIRST.png`
- Last Frame: `SCENE_001_LAST.png`
- Prompt:

```
The monk slowly opens the manuscript and looks down at its pages. Natural hand movement,
subtle facial expression change, stable facial identity, consistent clothing.
Static camera, cinematic candlelight.
```

Dla pierwszych testów używaj krótkich klipów, około 3–5 sekund.

**Krok 5. Kontrola spójności** — po wygenerowaniu klipu sprawdzasz:
- Czy twarz jest zgodna ze wzorcem?
- Czy strój nie zmienia się podczas animacji?
- Czy dłonie wyglądają naturalnie?
- Czy postać nie zmienia proporcji?
- Czy ostatnia klatka pasuje do kolejnego ujęcia?

Jeżeli występuje dryf twarzy, najlepiej poprawić obraz referencyjny lub uprościć ruch, zamiast próbować naprawiać wszystko promptem.

---

## 12. A co ze scenami z kilkoma postaciami?

To trudniejszy przypadek. Załóżmy, że mnich rozmawia z podróżniczką — potrzebujesz dwóch niezależnych referencji: `CHAR_001_MASTER.png` i `CHAR_002_MASTER.png`.

Najpierw generujesz wspólny kadr, przypisując każdej postaci jej miejsce w kadrze, a następnie animujesz go w LTX-2.5. Przy scenach dialogowych proponuję montaż naprzemienny:

- Ujęcie 1: mnich mówi,
- Ujęcie 2: podróżniczka słucha,
- Ujęcie 3: podróżniczka odpowiada,
- Ujęcie 4: wspólny plan.

To ogranicza ryzyko dryfu tożsamości i błędów animacji.

---

## 13. Kiedy jednak warto trenować LoRA?

| Sytuacja | Rekomendacja |
|---|---|
| Nowa postać w każdej historii | Referencje |
| 3–5 postaci w jednej historii | Character Library + Qwen-Image Edit |
| Jedna postać występująca w 50+ odcinkach | Rozważ własną LoRA |
| Postać powracająca w wielu historiach | Referencje + kontrola pozy |

Liczba 50 ujęć to praktyczny przykład, a nie techniczny próg opłacalności.

---

## 14. Dokumentacja i architektura ComfyUI

Dla realistycznych filmów AI na TikToka proponuję układ: **Character Library → Qwen-Image Edit + First/Last Frame → LTX-2.5 → montaż**.

Dodatkowo zapisywałbym dla każdego ujęcia: ID postaci i sceny, użyty model i jego wersję, prompt, obrazy referencyjne oraz parametry generowania. Dzięki temu będziesz mógł odtworzyć lub poprawić konkretne ujęcie, a nie zaczynać od początku.

Warto zbudować w ComfyUI **dwa osobne workflow**:
- **Character & Scene Generator** — tworzenie postaci i spójnych obrazów,
- **LTX-2.5 Video Generator** — animowanie zatwierdzonych klatek.

---

## 15. Workflow A: jedno zdjęcie → ta sama postać w różnych pozach

### Krok 1. Pobierz właściwy workflow

Zacznij od oficjalnego szablonu ComfyUI: **FLUX.2 [Klein] 9B: Image Edit**, wariant **Base**, a nie Distilled.

Wymagane pliki:
- model dyfuzyjny: `flux-2-klein-base-9b-fp8.safetensors`
- text encoder: `qwen_3_8b_fp8mixed.safetensors`
- VAE: `flux2-vae.safetensors`

Dokumentacja ComfyUI potwierdza dostępność osobnego workflow Image Edit dla 9B Base.

Struktura grafu:

| Element | Funkcja |
|---|---|
| Load Image | Wczytuje oryginalny portret |
| VAE Encode | Koduje obraz referencyjny |
| ReferenceLatent | Przekazuje instrukcję edycji |
| EmptySD3LatentImage | Określa rozmiar nowego obrazu |
| CLIP Text Encode | Prompt |
| SamplerCustomAdvanced | Generuje nowy obraz |
| VAE Decode | Dekoduje wynik |
| Save Image | Zapisuje wynik |

> Uwaga: to logika poszczególnych elementów, a nie instrukcja zastąpienia całego oficjalnego grafu. Zachowaj jego istniejące połączenia modelu, enkodera, samplera i harmonogramu szumu.

Konfiguracja początkowa do testów:

| Parametr | Wartość startowa |
|---|---|
| Model | FLUX.2 Klein 9B Base |
| Rozdzielczość | 768 × 1024 |
| Steps | 25 |
| CFG | 3.5 |
| Sampler | Euler |
| Seed | Stały podczas testów |

Liczba kroków i CFG są wartościami eksperymentalnymi, nie uniwersalnym optimum — porównaj je z domyślnymi ustawieniami oficjalnego szablonu.

### Krok 2. Generowanie nowych widoków twarzy

Zachowaj istniejący workflow Image Edit. Potrzebujesz następujących ujęć.

**Prompt 1 — twarz pod kątem 45°:**

```
Create a new photorealistic portrait of the person shown in the reference image.
Rotate the person's head to a three-quarter view, approximately 45 degrees to the left.
Preserve the person's identity and distinctive facial features:
- facial proportions
- eye spacing
- nose structure
- jawline
- lips
- hairline and hairstyle
Keep the same apparent age and facial expression. Natural studio lighting, plain background.
Do not change the person's identity.
```

Wygeneruj 4–8 wariantów, zmieniając seed. Wybierz obraz, który najlepiej zachowuje charakterystyczne cechy oryginału. Zapisz jako `character_01_face_45.png`.

**Prompt 2 — profil:**

```
Using the original portrait as the reference, create a photorealistic side-profile portrait
of the exact same person shown in the reference. The head is rotated 90 degrees to the left.
Preserve the original facial identity, nose structure, forehead, chin, jawline, hairline
and hairstyle. Neutral expression, soft studio lighting, plain background.
Do not introduce a different person.
```

Zapisz: `character_01_profile.png`.

> **Ważne:** z jednego zdjęcia frontalnego model nie zna dokładnego wyglądu profilu. Wygenerowany profil jest interpretacją — dlatego wymaga kontroli wizualnej.

### Krok 3. Wygeneruj całą sylwetkę

Zmień proporcje obrazu i rozdzielczość na **768 × 1344** (eksperymentalny format pionowy). Jeśli wystąpią problemy z anatomią, zacznij od mniejszej rozdzielczości.

```
Generate a photorealistic full-body photograph of the exact same person from the reference image.
Preserve the person's facial identity. The person is standing upright, facing the camera.
Full body visible from head to toe. Correct body proportions. Relaxed standing posture.
Arms resting naturally at the sides. Simple neutral clothing. Plain background, soft natural lighting.
Do not change the person's facial appearance.
```

Zapisz najlepszy wynik: `character_01_fullbody.png`. Ponieważ masz tylko portret, model musi wymyślić proporcje ciała, których nie widać — po wybraniu sylwetki traktuj ją jako dodatkową, stałą referencję.

### Krok 4. Multi-Reference

Modyfikuj workflow tak, aby korzystał z kilku zdjęć. Zamiast pojedynczej referencji użyj trzech:

| Rola | Plik | Zawartość |
|---|---|---|
| Reference 1 | `character_01_master.png` | Tożsamość twarzy |
| Reference 2 | `character_01_face_45.png` | Geometria twarzy pod kątem |
| Reference 3 | `character_01_fullbody.png` | Sylwetka |

Każdy obraz kodujesz za pomocą VAE Encode, a następnie przekazujesz do conditioning modelu. Najprościej skorzystać z gotowego rozwiązania **Multi ReferenceLatent** w rozszerzeniu [jonstreeter/ComfyUI-Flux2Klein-Enhancer](https://github.com/jonstreeter/ComfyUI-Flux2Klein-Enhancer). Rozszerzenie oferuje również Identity Feature Trainer, którego zadaniem jest wzmacnianie zgodności tożsamości podczas generowania. To opcjonalny dodatek — najpierw otestuj oficjalny workflow, ponieważ rozszerzenie może wymagać dodatkowej konfiguracji.

### Krok 5. Generowanie postaci w różnych scenach

Po przygotowaniu referencji możesz tworzyć sceny.

**Postać siedzi przy stole:**

```
Generate a cinematic photorealistic scene of the same person shown in the reference images.
The person is sitting at an old wooden table, reading an ancient manuscript.
Camera angle: three-quarter view. Preserve the facial identity from the original portrait
reference and the body proportions from the full-body reference. Natural seated posture.
Hands resting on the manuscript. Warm candlelight. Medieval library interior.
Do not change the person's facial features.
```

**Postać idzie przez las:**

```
Generate a photorealistic cinematic scene. The same person from the reference images is walking
along a narrow forest path. Full-body shot, camera positioned slightly to the side.
Preserve the original facial identity, hairstyle and body proportions. Natural walking posture.
Realistic anatomy. Misty forest, soft morning sunlight.
```

### Krok 6. Jak sprawdzić, czy to działa?

Przygotuj prosty zestaw testowy:

| Test | Oczekiwany rezultat |
|---|---|
| Twarz 45° | Zgodna geometrycznie z oryginałem |
| Profil | Wiarygodny profil tej samej osoby |
| Cała sylwetka | Zachowana twarz i naturalna anatomia |
| Postać siedząca | Ten sam wygląd w innym pozie i otoczeniu |
| Postać idąca | Spójny wygląd w nowym otoczeniu |

Podczas testów zapisuj seed, prompt i ustawienia. Jeżeli tożsamość twarzy zaczyna się zmieniać, najpierw sprawdź, czy referencje rzeczywiście przedstawiają spójną postać — dodawanie niedokładnych obrazów może pogorszyć rezultat.

### Krok 7. Czy potrzebujesz Qwen2.5-VL?

Na tym etapie nie jest konieczny. Możesz go dodać później do automatycznego tworzenia opisów, np.:

```
Analyze this reference portrait. Describe only stable visual characteristics:
- face shape
- eyes
- nose
- lips
- jawline
- hairstyle
- distinctive facial features
Do not describe clothing, background, lighting, camera angle or facial expression.
Return a concise English character description.
```

Taki opis pomaga zachować konsekwentne prompty, ale nie zastępuje obrazów referencyjnych.

---

## 16. Podsumowanie: rekomendowana kolejność pracy

1. **Jedno zdjęcie + trzy dodatkowe ujęcia** przy użyciu FLUX.2 Klein 9B Base.
2. **Wybór najlepszych ujęć** i utworzenie zestawu referencji (Character Library).
3. **Multi-Reference Image Edit** do generowania różnych scen.
4. **Weryfikacja spójności twarzy.**
5. **Dopiero potem animowanie obrazów w LTX-2.5**, a następnie montaż audio-first w Kdenlive.

---
