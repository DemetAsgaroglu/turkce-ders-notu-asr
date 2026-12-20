# özet ve soru istemleri
# vizedeki istemler korunmuş, soru isteminde biçim daha sıkı tanımlanmıştır:
# vizede 32 soru çıktısının 9'unda model soru yazmak yerine metni kopyalamıştı

SUMMARY_PROMPT = """Aşağıda bir üniversite dersinin konuşma metni var. Metin otomatik yazıya çevrildiği için hatalar içerebilir.
Bu bölümü Türkçe olarak en fazla 5 cümleyle özetle. Dersin teknik terimlerini koru. Sadece özeti yaz.

Metin:
{text}"""

QUESTION_PROMPT = """Aşağıda bir üniversite dersinin konuşma metni var. Metin otomatik yazıya çevrildiği için hatalar içerebilir.
Bu bölümde anlatılan kavramları ölçen tam olarak 3 Türkçe sınav sorusu yaz.
Kurallar:
- Konuşmacının cümlelerini kopyalama, kavramı sor.
- Her soru tek satır olsun ve soru işaretiyle bitsin.
- Cevap yazma, açıklama yazma.
Çıktı biçimi:
1. <soru>?
2. <soru>?
3. <soru>?

Metin:
{text}"""

# rag istemlerinde getirilen ders materyali metinden önce verilir
# model terimlerin doğru yazımını materyalden alabilir ama materyalde olup derste geçmeyen bilgiyi eklememelidir
CONTEXT_BLOCK = """Aşağıda bu dersle ilgili ders materyalinden alınmış bölümler var. Bunları yalnızca konuşma metnindeki
yanlış yazılmış teknik terimleri doğru anlamak için kullan. Materyalde olup konuşmada geçmeyen bilgiyi ekleme.

Ders materyali:
{context}

"""

TERM_BLOCK = """Bu derste geçebilecek teknik terimler: {terms}

"""


def build_prompt(task, text, context=None, terms=None):
    template = SUMMARY_PROMPT if task == "ozet" else QUESTION_PROMPT
    prefix = ""
    if context:
        prefix += CONTEXT_BLOCK.format(context=context)
    if terms:
        prefix += TERM_BLOCK.format(terms=", ".join(terms))
    return prefix + template.format(text=text)
