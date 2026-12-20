# Həftə 3 — Hesabat: Ulduz sxemi və analitik SQL

**Ad, soyad:** <ad soyad> · **Tələbə ID:** 2026201184 · **Qrup:** M656a
**Domen:** kitabxana (oxucu, kitab, götürmə) · **Filiallar:** <generatorun çap etdiyi 3 filial>
**Alətlər:** Python, SQLAlchemy, DuckDB

## 1. Domenin təhlili

Kitabxana şəbəkəsinin bir neçə filialı var. Oxucular filiallarda kitab götürür. Hər oxucunun
planı (standart/premium) və filialı var, bunlar zamanla dəyişə bilər. Hər götürmədə kitabın
qiymətinə və sayına görə gəlir yaranır. Kitabxana hansı filialın hansı ayda nə qədər işlədiyini,
hansı kitabların populyar olduğunu və artımın necə getdiyini bilmək istəyir.

**Dənəvərlik:** fakt cədvəlində bir sətir = bir oxucunun müəyyən gündə, müəyyən filialda
bir kitabı götürməsi (bir götürmə hadisəsi).

## 2. Sxem

- Əl ilə çəkilmiş sxem: `schema_hand.jpg`
- Kodla yazılmış sxem: `schema.mmd` (Mermaid erDiagram)
- DDL: `schema.sql`

Cədvəllər: `dim_date`, `dim_person` (SCD 2), `dim_item`, `fact_borrow`.
Məhdudiyyətlər: PRIMARY KEY, FOREIGN KEY, NOT NULL və CHECK (`quantity` 1–4,
`price` > 0, `valid_from` < `valid_to`, `plan` yalnız standart/premium, `category` A–D).

## 3. Yükləmə

Data `load.py` ilə Python və SQLAlchemy vasitəsilə yükləndi, bütün sorğular parametrlidir.
`dim_date` bir `INSERT … SELECT` ilə `range()` funksiyasından yaradıldı (2026-01-01 – 2026-12-31).

| Cədvəl | Sətir sayı |
|---|---|
| dim_date | <365> |
| dim_item | <300> |
| dim_person | <rəqəm> |
| fact_borrow | <25000> |

(`dim_person` 800 ilkin oxucu + `<N>` SCD 2 versiyasından ibarətdir.)

## 4. SCD tip 2

`changes` faylındakı dəyişikliklər `dim_person`-a SCD 2 kimi tətbiq edildi: hər dəyişiklikdə
köhnə sətrin `valid_to` tarixi bağlanır, yeni sətir `valid_from = changed_at` ilə açılır,
cari versiyada `is_current = true` və `valid_to = 9999-12-31` olur. Fakt sətri hadisənin
tarixində etibarlı olan versiyaya bağlanır.

Ən çox dəyişikliyi olan oxucu: `person_id = <rəqəm>` (<N> versiya).
Sorğu: `queries/scd2_versions.sql`

```
<sorğunun nəticəsini bura yapışdırın>
```

## 5. Analitik sorğular

### a) Filial üzrə aylıq hadisə sayı və gəlir (CTE)
Fayl: `queries/a.sql`
```
<ilk 5–10 sətir>
```

### b) Hər ayın top-3 kitabı
Fayl: `queries/b.sql`
```
<ilk sətirlər>
```
**Seçim: RANK.** Bərabər sayda götürülən kitablar eyni yer alır, "top-3" mənası qorunur.
`DENSE_RANK` bərabərlikdən sonra yer atlamır, amma 3-dən çox kitab qaytara bilər.
Bu hesabatda yerlərin sıra nömrəsi vacib olduğu üçün RANK seçdim.

### c) Filial üzrə aylıq artım faizi (LAG)
Fayl: `queries/c.sql`. İlk ayda əvvəlki ay olmadığı üçün nəticə NULL-dur.
Sıfıra bölməni `NULLIF` ilə əngəllədim.
```
<ilk sətirlər>
```

### d) Heç vaxt götürülməyən kitablar (anti-join)
Fayl: `queries/d.sql` (LEFT JOIN … WHERE f.item_key IS NULL)
```
<nəticə: <N> sətir>
```
<Nəticə boşdursa:> 25 000 götürmə 300 kitaba bölündüyü üçün bütün kitablar ən azı
bir dəfə götürülüb. Boş nəticə düzgün cavabdır.

### e) SCD 2 və SCD 1 ilə filial üzrə gəlir
Fayl: `queries/e.sql`
| Filial | SCD 2 gəliri | SCD 1 gəliri | Fərq |
|---|---|---|---|
| <filial 1> | <...> | <...> | <...> |
| <filial 2> | <...> | <...> | <...> |
| <filial 3> | <...> | <...> | <...> |
| **Cəmi** | <...> | <...> | **0** |

**Fərq niyə yaranır?** SCD 2 gəliri götürmə anında oxucunun olduğu filiala yazır. SCD 1 isə
oxucunun bugünkü filialına yazır, yəni keçmiş gəlir sanki həmişə cari filialda yaranıb.
Filial dəyişən oxucuların gəliri bir filialdan digərinə "köçür", ona görə filial üzrə
rəqəmlər fərqlənir, amma ümumi cəm eynidir.
**Hansı düzgündür?** Keçmiş dövrün performansını ölçmək üçün (hansı filial nə qazanıb)
SCD 2 düzgündür. Bugünkü quruluşa görə plan və büdcə üçün isə rəhbər SCD 1 görünüşünü
istəyə bilər.

### f) EXPLAIN ANALYZE: indeksdən əvvəl və sonra
Ən yavaş sorğu: `<hansı>` (vaxt: <... ms>).

İndeksdən əvvəl: `screenshots/<fayl>.png`
```
<EXPLAIN ANALYZE çıxışının əsas hissəsi, vaxt>
```
Yaradılan indeks: `CREATE INDEX idx_fact_person ON fact_borrow(person_key);`

İndeksdən sonra: `screenshots/<fayl>.png`
```
<EXPLAIN ANALYZE çıxışının əsas hissəsi, vaxt>
```
**Nəticə:** <vaxt X ms-dən Y ms-ə düşdü və plan SEQ_SCAN-dan INDEX_SCAN-a keçdi.
Fərq görünmürsə yazın: sorğu bütün cədvəli oxuyur, indeks yalnız seçici filtrdə
(məsələn `WHERE person_key = 5`) kömək edir.>

## 6. SQL injection (lokal test bazasında)

Fayl: `sql_injection_demo.py`

1. **Zəif funksiya** (f-string ilə sətir birləşdirmə). Giriş `' OR '1'='1` olanda
   şərt həmişə doğru olur və cədvəlin bütün <N> sətri qaytarılır.
2. **Düzəliş:** parametrli sorğu (`WHERE branch = :b`). Eyni giriş indi bütöv mətn kimi
   axtarılır, belə filial olmadığı üçün 0 sətir qaytarılır.

| Giriş | Zəif funksiya | Parametrli funksiya |
|---|---|---|
| `Yasamal` (normal) | <N> sətir | <N> sətir |
| `' OR '1'='1` | <bütün sətirlər> | 0 sətir |

Ekran görüntüsü: `screenshots/<fayl>.png`

## 7. Maraqlı məsləhətlərdən öyrəndiklərim

1. **Mermaid `erDiagram`:** əl ilə çəkdiyim sxemi kodla yazmağı öyrəndim, belə sxem də Git-də
   versiyalanır və dəyişiklikləri `diff` ilə görmək olur.
2. **`range()` ilə `dim_date`:** bütün tarixləri tək `INSERT … SELECT` ilə yaratmağı öyrəndim,
   dövrə yazmağa ehtiyac qalmır.
3. (istəyə görə) **`QUALIFY`:** pəncərə funksiyasının nəticəsini alt sorğusuz süzməyi
   öyrəndim, b sorğusunu qısaltdı.

## 8. Qərarlar və qeydlər

Ətraflı: `DECISIONS.md`. Süni intellekt istifadəsi: `AI_USAGE.md`.