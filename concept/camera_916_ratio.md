# Prompty dla LTX‑2.5 (pion 9:16)

## 1. Szablon uniwersalny

```
A photorealistic cinematic scene in vertical 9:16 format.

SUBJECT: [postać: wygląd, ubiór, emocje]

ENVIRONMENT: [lokalizacja, atmosfera, światło, tło]

CAMERA AND COMPOSITION: A stable cinematic [medium shot / medium-wide shot /
wide full-body shot]. The subject is centered in the vertical frame.
Camera at [eye level / chest level], positioned far enough away to
accommodate the entire planned movement. Subject occupies approximately
[50–70]% of the frame height. Ample space on both sides. Head, arms,
hands and fingertips remain fully visible throughout the entire shot.
No cropped limbs.

HAND POSITION AND MOVEMENT: [pozycja początkowa rąk].
The character slowly and naturally [jeden konkretny gest]. Both hands
remain anatomically correct, five fingers per hand. Smooth wrist
articulation. No sudden or exaggerated gestures.

CAMERA MOVEMENT: [static camera / slow dolly backward / gentle tracking].
Consistent framing throughout.

LIGHTING: [kierło światła, cienie, atmosfera].

MOTION: Natural human movement, realistic body mechanics, smooth
transitions, consistent anatomy.

FINAL POSE: [pozycja i kadrowanie na końcu ujęcia].
```

---

## 2. Najważniejsza zasada kadrowania: **odległość kamery**

Jeśli postać rozkłada ręce na boki, samo `full-body shot` **nie wystarczy** — model pokaże całą sylwetkę, ale obetnie dłonie. Lepsze jest jawne odejście kamerą:

```
Wide full-body shot, subject distant from camera, occupying less than
50% of the frame width, with both arms fully extended and fully visible.
Generous empty space on both sides. Static camera.
```

### Tabela zwrotów kadrowych

| Sformułowanie | Efekt |
|---|---|
| `Full-body shot` / `subject distant from camera` | postać mniejsza w kadrze |
| `Wide shot` | więcej otoczenia |
| `Camera positioned farther away` | więcej przestrzeni wokół |
| `Centered composition` | postać na środku |
| `Ample headroom` | miejsce nad głową |
| `Generous space on both sides` | miejsce na ręce |
| `No cropped limbs / nothing cropped` | próba uniknięcia ucięcia kończyn |
| `Static camera` | stabilniejsze kadrowanie |

---

## 3. Lepsze rozwiązanie: dobierz gest do pionu

Pion 9:16 nie lubi szerokiego rozłożenia ramion — mała postać i tak będzie słabo czytelna na telefonie. Lepsze są gesty **wertykalne lub skupione blisko ciała**:

| Wariant | Prompt |
|---|---|
| **A. Ręce ku niebu** | A mystical woman slowly raises both hands toward the sky, looking upward. Vertical composition, medium full-body shot, both hands visible. |
| **B. Dłonie przed klatką** | A spiritual woman brings her hands together in front of her chest, surrounded by glowing particles. Medium shot, vertical 9:16. |
| **C. Dłoń w stronę kamera** | A mysterious woman slowly extends one hand toward the camera, as if inviting the viewer into another world. Vertical cinematic portrait, medium shot. |

---

## 4. Gotowe prompty (przykładowe ujęcia)

### Ujęcie A — postać wykonuje gest

```
Vertical 9:16 cinematic composition. A mysterious woman stands in an ancient
hall. Medium-wide shot, static camera. She slowly raises both hands from her
waist toward the sky. Her elbows remain slightly bent. Her hands stay in front
of her body, clearly separated from each other. Natural hand anatomy, relaxed
fingers, realistic wrist movement. Soft golden light illuminates her face and
hands. Slow, controlled movement. Her entire silhouette stays fully inside the
frame, nothing cropped.
```

### Ujęcie B — zbliżenie na dłonie

```
Cinematic close-up of a woman's hands, vertical 9:16 composition. Both hands
are positioned in front of her chest. Her fingers slowly open as a small golden
light appears between her palms. Natural finger proportions, realistic skin
texture, subtle controlled movement. Camera remains static. Shallow depth of
field, warm cinematic lighting. Both hands remain fully visible throughout.
```

### Ujęcie C — odjazd kamery (dolly out)

```
Wide shot, vertical 9:16. The camera is positioned far enough away to show the
complete arm span. The character occupies approximately 50% of the frame height.
Both fingertips remain inside the frame, with visible empty space on both sides.
```

### Ujęcie D — kamera odjeżdza w rytm gestu

```
As the character slowly opens her arms, the camera gently dollies backward,
keeping the entire silhouette inside the vertical frame at a constant scale.
Static framing relative to the subject, no cropping.
```

### Ujęcie E — First & Last Frame (FLF2V)

```
A photorealistic cinematic scene, vertical 9:16. A mysterious woman stands in a
misty ancient temple. She begins with both arms relaxed beside her body. Over the
course of the shot she slowly raises her arms outward into a gentle spiritual
gesture. Her elbows remain slightly bent, her hands move naturally. The motion is
continuous, anatomically realistic. Both hands remain visible throughout. The
camera stays static at a medium-wide distance. Her face, position, clothing and
body proportions remain consistent. Soft golden light gradually intensifies around
her hands. The movement ends with both arms gently extended, palms facing upward.
Atmospheric, realistic, cinematic.
```

### Ujęcie F — wariant „bezpieczny" (najmniejsze ryzyko ucięcia rąk)

```
Vertical 9:16 cinematic composition. A mystical woman stands in the center of an
enchanted clearing, surrounded by soft golden light. Wide full-body shot, camera
positioned far enough away to show her entire body and both fully extended arms.
The woman slowly raises her arms outward in a spiritual gesture. Her entire
silhouette, including both hands and fingertips, remains fully visible within the
frame throughout the entire shot. Generous space around the subject, balanced
composition, no body parts cropped. Static camera, subtle atmospheric movement,
cinematic lighting, realistic details.
```

---

## 5. Workflow dla First & Last Frame (LTX‑2.5)

1. Wygeneruj **obraz początkowy** w proporcjach **9:16**. Upewnij się, że postać **i ręce** mieszczą się w kadrze.
2. Wygeneruj **obraz końcowy** — **ta sama skala postaci**, ten sam kadr, tylko zmieniona pozycja rąk/sylwetki.
3. **W obu obrazach zostaw marginesy bezpieczeństwa** (góra, dół, boki).
4. Prompt ruchu:

```
The woman slowly raises her arms while maintaining her position in the center of
the frame. Static wide camera shot. Her entire body and both hands remain visible
throughout the movement. Gentle, natural motion, cinematic atmosphere.
```

---

## 6. Ściąga — „najważniejsze" frazy

```
Vertical 9:16 cinematic composition
Wide full-body shot
Camera positioned farther away / subject distant from camera
Both hands and fingertips remain fully visible
Generous space on both sides, ample headroom
No cropped limbs
Centered composition
Static camera
Consistent anatomy, natural human movement
Character position, clothing and proportions remain consistent
```

**Uwaga:** te sformułowania zwiększają szansę na dobre kadrowanie, ale **nie gwarantują go**. Kadruje się głównie odległością kamery + dobrem gestu do formatu pionu.