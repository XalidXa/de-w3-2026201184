# Qərar jurnalı

## Qərar 1: Faktın dənəvərliyi
**Seçim:** bir sətir = bir oxucunun müəyyən gündə, müəyyən filialda bir kitabı götürməsi.
**Rədd edilən alternativ:** aylıq və ya filial üzrə aqreqat sətir.
**Səbəb:** aqreqatda detal itir. Top-3 kitab, oxucu versiyası və filial kəsimləri mümkün olmazdı. Detal səviyyəsindən istənilən aqreqat çıxarmaq olur, əksinə olmur.

## Qərar 2: Surroqat açar
**Seçim:** `person_key` və `item_key` sintetik tam ədədlərdir, `person_id` və `item_id` isə biznes (təbii) açar kimi saxlanılır.
**Rədd edilən alternativ:** `person_id`-ni birbaşa PRIMARY KEY etmək.
**Səbəb:** SCD 2-də eyni oxucunun bir neçə versiyası olur, ona görə `person_id` təkrarlanır və PK ola bilməz. Surroqat açar hər versiyaya ayrıca kimlik verir və fakt sətri hadisənin tarixində etibarlı versiyaya bağlana bilir.

## Qərar 3: SCD tipi
**Seçim:** oxucu ölçüsündə (filial, plan) SCD tip 2.
**Rədd edilən alternativ:** SCD tip 1 (üzərinə yazmaq).
**Səbəb:** SCD 1 keçmiş gəliri oxucunun bugünkü filialına yazır və tarixi silir. SCD 2 hər götürməni o gün oxucunun olduğu filiala aid edir. Bu, keçmiş dövrün hesabatı üçün düzgündür.

## Qərar 4: Filialın iki mənası
**Seçim:** `fact_borrow.branch` hadisənin baş verdiyi filialdır, `dim_person.branch` isə oxucunun mənsub olduğu filialdır. İkisi ayrı saxlanılır.
**Rədd edilən alternativ:** yalnız birini saxlamaq.
**Səbəb:** oxucu başqa filialda da kitab götürə bilər. a və c sorğuları hadisənin filialı ilə, e sorğusu isə oxucunun filialı ilə işləyir.
