# Blueprint produkcyjny: short film AI „List" (30 s, TikTok 9:16)

## 1. Karta projektu

| Element | Wartość |
|---|---|
| **Gatunek** | Mistycyzm, tajemnica, dramat psychologiczny |
| **Tematyka** | Przeznaczenie, samotność, przebaczenie, druga szansa |
| **Długość** | ok. 30 s |
| **Format** | 9:16 (pionowy), TikTok / Reels / Shorts |
| **Styl** | Fotorealizm, filmowy, melancholijny |
| **Język narracji** | Polski (osobny plik audio) |

### Logline
Samotna kobieta wraca wieczorem do domu. Na wycieraczce znajduje list napisany **jej własnym pismem**, z datą sprzed dziesięciu lat. W środku jest jedno zdanie: *„Nie czekaj, aż będzie za późno. Zadzwoń do mamy."* Podnosi telefon. Po chwili słyszy głos matki. Finał: *„Czasami największym cudem jest szansa, którą wciąż mamy."*

---

## 2. Podział na sceny i wybór modelu

Zasada przewodnia:

- **LTX-2.5 First & Last Frame** → sceny z wyraźną transformacją stanu (dwa konkretne kadry: „przed" i „po").
- **Wan 2.2 Image-to-Video** → sceny z subtelną mimiką i delikatnym ruchem kamery (jeden obraz referencyjny).

Seed zapisuj dla każdego ujęcia — nie licz na powtarzalność tożsamości między różnymi modelami.

---

## 3. Sceny

### SCENA 1 — Tajemnicza koperta (0–5 s) · **Wan 2.2 I2V**

**Prompt obrazu (start):**
```
Photorealistic cinematic scene, a lonely 32-year-old Polish woman with 
shoulder-length dark brown hair, wearing a beige wool coat, standing in a 
dimly lit apartment hallway at night. She notices an old cream-colored 
envelope lying on the wooden floor near her apartment door. Warm tungsten 
lighting, realistic Polish apartment interior, mysterious atmosphere, 
cinematic photography, 35mm lens, shallow depth of field, natural skin 
texture, subtle film grain, vertical 9:16 composition.
```

**Motion prompt:**
```
The woman slowly walks toward the envelope. She stops, looks down with 
curiosity and hesitation. The camera slowly pushes in toward her face. Her 
expression changes from tiredness to surprise. Subtle natural breathing, 
realistic body movement, soft flicker of the hallway light. Slow cinematic 
camera movement, photorealistic, natural motion, mysterious atmosphere.
```

**Narrator:** *„Pewnego wieczoru znalazła list, którego nikt nie powinien był napisać."*

---

### SCENA 2 — List z przeszłości (5–11 s) · **LTX-2.5 FLF2V**

**First frame:**
```
Extreme close-up of a woman's hands holding an old cream-colored sealed 
envelope. The envelope looks aged, slightly yellowed, with realistic paper 
texture. Warm dim apartment lighting, cinematic macro photography, shallow 
depth of field, photorealistic, vertical 9:16 composition.
```

**Last frame:**
```
Extreme close-up of the same woman's hands holding an unfolded handwritten 
letter. The same aged cream-colored paper, warm dim apartment lighting. The 
woman's hands are slightly trembling. The letter occupies the center of the 
frame. Cinematic macro photography, photorealistic, shallow depth of field, 
vertical 9:16 composition.
```

**Motion prompt:**
```
A continuous cinematic close-up shot. The woman carefully opens the old 
envelope and slowly pulls out a folded letter. Her fingers tremble slightly 
as she unfolds the paper. The camera gently moves closer to the letter. 
Natural hand movements, realistic paper physics, subtle shadows, soft warm 
lighting. The movement begins with the sealed envelope and ends with the 
fully unfolded letter. Slow, deliberate motion, mysterious atmosphere, 
photorealistic cinematic realism.
```

**Narrator:** *„Pismo było znajome. Data wskazywała dzień sprzed dziesięciu lat."*

> ⚠️ **Nie generuj czytelnego polskiego tekstu w modelu wideo.** Napis na liście dodaj w postprodukcji jako osobną warstwę tekstową.

---

### SCENA 3 — Wiadomość (11–16 s) · **Wan 2.2 I2V**

**Prompt obrazu:**
```
Photorealistic cinematic close-up of a 32-year-old Polish woman with dark 
brown hair reading an old letter. Her eyes slowly fill with tears. Her 
expression reveals shock, sadness and recognition. Warm light illuminates 
one side of her face. The background is softly blurred. Intimate emotional 
cinematography, 85mm portrait lens, realistic skin details, subtle film 
grain, vertical 9:16 composition.
```

**Motion prompt:**
```
The woman reads the letter silently. Her eyes move slowly across the page. 
She blinks, holding back tears. Her breathing becomes slightly deeper. Her 
lips tremble almost imperceptibly. The camera slowly pushes closer to her 
face. Extremely subtle facial animation, natural human emotion, no 
exaggerated acting, photorealistic cinematic realism.
```

**Narrator:** *„Na kartce było tylko jedno zdanie..."*
**Napis:** *„Nie czekaj, aż będzie za późno. Zadzwoń do mamy."*

---

### SCENA 4 — Telefon (16–23 s) · **LTX-2.5 FLF2V**

**First frame:**
```
Photorealistic cinematic medium shot of the same 32-year-old Polish woman 
sitting alone on a sofa in a dimly lit apartment. She holds an old letter in 
one hand. A smartphone rests on the wooden coffee table. Her expression is 
sad and thoughtful. Warm evening light from a table lamp, realistic Polish 
apartment interior, cinematic composition, vertical 9:16.
```

**Last frame:**
```
Photorealistic cinematic medium shot of the same woman sitting on the same 
sofa. She holds a smartphone against her ear. A small emotional smile 
appears on her face. The old letter rests on the coffee table. Warm 
intimate lighting, subtle tears in her eyes, realistic Polish apartment 
interior, cinematic composition, vertical 9:16.
```

**Motion prompt:**
```
A continuous emotional cinematic shot. The woman looks at the letter in her 
hand. She gently places it on the coffee table. After a brief hesitation, 
she reaches for her smartphone. She picks up the phone, looks at the screen, 
and slowly raises it to her ear. Her expression gradually changes from 
sadness to fragile hope. Natural human movement, realistic hand anatomy, 
subtle emotional acting. The camera remains almost stationary, with a very 
slow cinematic push-in. Warm intimate lighting, photorealistic realism.
```

**Narrator:** *„Przez lata odkładała tę rozmowę. Tym razem postanowiła nie czekać."*

---

### SCENA 5 — Zakończenie (23–30 s) · **Wan 2.2 I2V**

**Prompt obrazu:**
```
Photorealistic cinematic portrait of a 32-year-old Polish woman sitting 
beside an apartment window at night, holding a smartphone to her ear. A 
single tear runs down her cheek, but she is smiling gently. Warm golden 
light illuminates her face. Soft rain falls outside the window. Intimate 
emotional atmosphere, cinematic portrait photography, 85mm lens, shallow 
depth of field, natural skin texture, vertical 9:16.
```

**Motion prompt:**
```
The woman listens silently to the voice on the phone. A single tear slowly 
rolls down her cheek. Her expression softens into a genuine, relieved smile. 
She closes her eyes for a brief moment. Rain gently moves across the window 
in the background. The camera slowly moves closer. Natural subtle facial 
movement, emotional cinematic realism, soft warm lighting.
```

**Narrator:** *„Bo czasami największym cudem jest szansa, którą wciąż mamy."*
**Napis końcowy:** *„Do kogo powinieneś dziś zadzwonić?"*

---

## 4. Parametry generowania (start)

| Parametr | LTX-2.5 FLF2V | Wan 2.2 I2V |
|---|---|---|
| Format | 9:16 | 9:16 |
| Rozdzielczość robocza | 576 × 1024 | 480 × 832 |
| FPS | 24 | 16 |
| Długość klipu | 5–7 s | ~5 s |
| Ruch kamery | slow push-in | slow push-in |
| Seed | zapisywać | zapisywać |

**Uwagi techniczne:**
- W LTX-2.5 liczba klatek musi spełniać warunek **(F − 1) % 8 == 0**.
- Na RTX PRO 4000 Blackwell sprawdź dostępny VRAM — oficjalne wymagania lokalnego LTX-2.5 są wysokie, może być potrzebny wariant skwantyzowany lub offloading.
- Te wartości to punkt startowy testów, nie uniwersalne ustawienia.

---

## 5. Uniwersalny negative prompt

```
cartoon, anime, illustration, CGI appearance, plastic skin, uncanny valley, 
unnatural facial expressions, distorted face, deformed hands, extra fingers, 
missing fingers, duplicated limbs, inconsistent anatomy, flickering, 
temporal inconsistency, morphing, warped objects, unstable background, 
unrealistic camera movement, oversaturated colors, artificial lighting, 
blurry details, low quality, watermark, subtitles, text artifacts
```

---

## 6. Spójność bohaterki między dwoma modelami

1. Wygeneruj **jeden portret referencyjny** bohaterki.
2. Używaj go jako base przy tworzeniu każdego first/last frame.
3. Powtarzaj w każdym prompcie **stały opis postaci**:

```
A 32-year-old Polish woman, shoulder-length dark brown hair, oval face, 
brown eyes, natural facial features, minimal makeup, beige wool coat, 
realistic skin texture
```

> Seed nie gwarantuje zachowania tożsamości między różnymi modelami — kluczowy jest stały opis słowny + kadr referencyjny.

---

## 7. Dźwięk i montaż

Ścieżki audio (miks osobno):

1. **Narracja PL** — spokojna, lekko tajemnicza.
2. **Ambient + fortepan** — cienkie, melancholijne podłoże.
3. **Deszcz** — narasta w scenie 5.
4. **Szeleszczenie papieru** — scena 2.
5. **Cichy sygnał wybierania numeru** — scena 4.
6. **Głos matki** — wyciszony, niemal podprogowy (scena 5).

Nagranie/wygenerowanie narracji jako osobny plik i dopasowanie do scen eliminuje problem polskiej wymowy w modelu wideo.

---

## 8. Rekomendacja produkcyjna — kolejność testów

| Kolejność | Scena | Model | Co weryfikujemy |
|---|---|---|---|
| 1 | Scena 2 | LTX-2.5 FLF2V | Czy model wiarygodnie animuje otwieranie listu (dłonie, fizyka papieru)? |
| 2 | Scena 3 | Wan 2.2 I2V | Czy model pokazuje subtelne emocje na twarzy? |
| 3 | Sceny 1, 4, 5 | wg przypisania | Generowanie pozostałych ujęć |

Taka kolejność oszczędza czas i GPU, bo najryzykowsze technicznie elementy sprawdzasz na dwóch kluczowych testach, zanim wygenerujesz pełny materiały.

---

## 9. Materiały źródłowe

- **LTX-2.5 First & Last Frame:** `ltx.io/blog/first-last-frame-ai-video`
- **Wan 2.2 w ComfyUI:** `docs.comfy.org/tutorials/video/wan/wan2_2`
