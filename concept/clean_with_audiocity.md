# Audacity: czyszczenie pliku FLAC (narracja / TTS)

**Zakres:** najczęstsze problemy w mowie — trzaski i kliknięcia, clipping, nierówna głośność, ciche słowa, nagłe „przesterowania".

## Zasady ogólne (zanim zaczniesz)

1. **Zawszo rób kopię zapasową** — oryginał FLAC zostaje nietknięty.
2. **Jedna zmiana na raz** — po każdym efekcie odsłuchaj wynik.
3. **Zbyt好 zeszło → `Ctrl + Z`.** Lepszy lekko „surowy" plik niż przeprocesowany.
4. **Robicz naprawy techniczne przed kompresją.** Kompresja podnosi ciche fragmenty — jeśli usuniesz trzaski po kompresji, klikniecie może być już słyszalniejsze i wtopione w szum.

## Kolejność pracy (master order)

| # | Krok | Kiedy POMIJAĆ |
|---|---|---|
| 0 | Kopia zapasowa | nigdy |
| 1 | Inspekcja (Show Clipping, zoom) | nigdy |
| 2 | Usuwanie kliknięć / popów | tylko gdy faktycznie występują |
| 3 | Noise Reduction | gdy TTS jest czysty (brak syczenia, bumu, szumu tła) |
| 4 | Clip Fix | gdy nie ma clippingu |
| 5 | Compressor | nigdy (podstawa) |
| 6 | Loudness Normalization −16 LUFS | nigdy (podstawa) |
| 7 | Limiter (opcjonalnie) | gdy po kompresji nie ma ostrych pików |
| 8 | Odsłuch całości | nigdy |
| 9 | Export FLAC | nigdy |

---

### Krok 0. Kopia zapasowa

```
input.flac              → plik roboczy
input_original.flac     → oryginał (nienaruszalny)
```

### Krok 1. Inspekcja

1. Otwórz plik (File → Open lub przeciągnij do Audacity).
2. Włącz **View → Show Clipping**.
3. Przyjrzyj się przebiełgowi: pionowe znaczniki = wykryty clipping; „spłaszczone", kwadratowe szczyty = potwierdzone przesterowanie.

| Obserwacja | Działanie |
|---|---|
| Brak clippingu | pomiń Krok 4 |
| Kilka przesterowanych miejsc | Clip Fix, potem dokładnie odsłuchaj |
| Ciągły clipping | Clip Fix + rozważ obniżenie ogólnego zysku przed kompresją |

### Krok 2. Kliknięcia i popy

- **Zaznacz:** `Ctrl + A` (albo tylko fragment z kliknięciem).
- **Użyj:** **Effect → Repair → Repair** (preferowane) — działa better than manual deletion.
- **Alternatywa:** silny zoom (`Ctrl + 1`), zaznaczenie samego kliku → `Z` (Delete) → posłuchaj przejścia.
- Słuchaj momentu po naprawie — jeśli powstał „dziuraw" luk, cofnij i spróbuj **Repair** zamiast usuwania.

### Krok 3. Noise Reduction (tylko jeśli jest realny szum)

> ⚠️ Najczęstszy błąd początkujących: nadmierne NR → mowa brzmi „pod wodą" / metalicznie. Jeśli tak zabrzmi — `Ctrl + Z` i zmniejsz.

1. Zaznacz **1–2 s czystego szumu** (cisja w tle) → **Effect → Noise Reduction → Get Noise Profile**.
2. `Ctrl + A` → znowu **Noise Reduction** → **OK**.

| Ustawienie | Wartość startowa |
|---|---|
| Noise Reduction (dB) | 6 dB |
| Sensitivity | 4 |
| Frequency smoothing | 3 |

**Zasada:** mniej znaczy więcej. Zawsze zacznij od最小的nej wartości.

### Krok 4. Clip Fix (tylko jeśli clipping istnieje)

`Effect → Volume and Compression → Clip Fix`

| Ustawienie | Wartość |
|---|---|
| Threshold | 95% |
| Reduce amplitude to allow repair | włączone |

Po apply: sprawdź, czy zniekształcenie zniknęło i czy głos nadal brzmi naturalnie. Jeśli pojawiły się artefakty — `Ctrl + Z`.

### Krok 5. Compressor

To tutaj naprawiasz „ciche, potem głośne". `Ctrl + A` → **Effect → Volume and Compression → Compressor**

| Ustawienie | Wartość |
|---|---|
| Threshold | **−20 dB** |
| Ratio / Compression | 3:1 |
| Attack Time | 0.2 s |
| Release Time | 1.0 s |
| Make-up Gain | Off (na tym etapie) |
| Compress Based on Peaks | Off (dla mowy zwykle lepiej) |

**Efekt:** ciche słowa są słyszalne, akcenty nie „wybuchają", dynamika jest wyrównana.

### Krok 6. Loudness Normalization

`Ctrl + A` → **Effect → Volume and Compression → Loudness Normalization**

| Ustawienie | Wartość |
|---|---|
| Method | Perceived Loudness (LUFS) |
| Target Loudness | **−16 LUFS** |
| Normalize Stereo Channels Independently | Off |

−16 LUFS to dobry cel dla mowy / podcastu / TTS. (Dla platform wideo czasem lepiej −14 LUFS — sprawdź wymogi docselnej platformy.)

### Krok 7. Limiter (opcjonalnie)

Tylko jeśli po kompresji zostaną pojedyncze ostre piki (krzyk, nieoczekiwany akcent).

| Ustawienie | Wartość |
|---|---|
| Type | Soft Limit |
| Limit To | −1 dB |

Wiele nagrań TTS **nie potrzebuje** limitiera po kompresji + normalizacji.

### Krok 8. Odsłuch całości

Checklista: kliknięcia zniknęły? brak clippingu? ciche słowa słyszalne? brak nagłych skoków? mowa nadal brzmi naturalnie? Jeśli nie → `Ctrl + Z` i skoryguj kompresor.

### Krok 9. Export

**File → Export → Export Audio → FLAC Files (*.flac)**

| Ustawienie | Wartość |
|---|---|
| Format | FLAC |
| Sample Rate | **tak sam jak w źródle** |
| Bit depth | tak jak w źródle, albo 24-bit |
| Kanały | mono zostaje mono (narracji nie zamieniaj na stereo) |
| Nazwa | np. `recording_cleaned.flac` |

---
