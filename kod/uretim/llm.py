# yerel llm sarmalayıcısı: 4 bit nicemlenmiş model, toplu (batch) ve deterministik üretim
# isteğe bağlı olarak qlora adaptörü yüklenir
# metin internete gönderilmez; model ilk çalıştırmada huggingface'ten iner

import gc
import os

LLM_MODEL = os.environ.get("LLM_MODEL", "Qwen/Qwen3-4B")
MAX_NEW_TOKENS = 400


class LocalLLM:
    streamer = None  # demo, üretilen metni yazıldıkça göstermek için atar

    def __init__(self, model_name=LLM_MODEL, adapter=None, batch_size=8, max_new_tokens=MAX_NEW_TOKENS):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

        self.torch = torch
        self.model_name = model_name
        self.adapter = adapter
        self.batch_size = batch_size
        self.max_new_tokens = max_new_tokens
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        # toplu üretimde dolgu sola yapılır, böylece tüm örnekler aynı konumdan üretmeye başlar
        self.tokenizer.padding_side = "left"
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        settings = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.float16,
                                      bnb_4bit_quant_type="nf4")
        self.model = AutoModelForCausalLM.from_pretrained(model_name, quantization_config=settings,
                                                          device_map="cuda")
        if adapter:
            from peft import PeftModel
            self.model = PeftModel.from_pretrained(self.model, adapter)
        self.model.eval()

    def _format(self, prompt):
        return self.tokenizer.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False,
                                                  add_generation_prompt=True, enable_thinking=False)

    # istem listesini toplu olarak üretir; örnekleme kapalı (greedy), aynı girdi aynı çıktıyı verir
    def generate(self, prompts):
        outputs = []
        for start in range(0, len(prompts), self.batch_size):
            outputs += self._generate_batch([self._format(p) for p in prompts[start:start + self.batch_size]])
        return outputs

    # uzun istemlerde (rag) bellek yetmezse grup ikiye bölünüp yeniden denenir
    def _generate_batch(self, batch):
        try:
            return self._run(batch)
        except self.torch.cuda.OutOfMemoryError:
            if len(batch) == 1:
                raise
        # except bloğunun dışında: hata nesnesi bırakılmadan bellek boşalmaz
        gc.collect()
        self.torch.cuda.empty_cache()
        half = len(batch) // 2
        print(f"bellek yetmedi, grup bölündü: {len(batch)} -> {half}", flush=True)
        return self._generate_batch(batch[:half]) + self._generate_batch(batch[half:])

    def _run(self, batch):
        inputs = self.tokenizer(batch, return_tensors="pt", padding=True).to(self.model.device)
        with self.torch.no_grad():
            generated = self.model.generate(**inputs, max_new_tokens=self.max_new_tokens, do_sample=False,
                                            pad_token_id=self.tokenizer.pad_token_id,
                                            streamer=self.streamer if len(batch) == 1 else None)
        texts = [self.tokenizer.decode(row, skip_special_tokens=True)
                 for row in generated[:, inputs["input_ids"].shape[1]:]]
        return [t.replace("<think>", "").replace("</think>", "").strip() for t in texts]

    def show_live(self):
        from transformers import TextStreamer
        self.streamer = TextStreamer(self.tokenizer, skip_prompt=True, skip_special_tokens=True)

    def describe(self):
        return {"llm": self.model_name, "adaptor": self.adapter, "max_new_tokens": self.max_new_tokens,
                "nicemleme": "nf4-4bit", "ornekleme": "greedy"}


class ExtractiveBaseline:
    """LLM'siz çıkarımsal taban çizgisi (Lead-k ve terim yoğunluğu).

    GPU olmadan işlem hattını uçtan uca sınamak ve LLM'den bağımsız bir karşılaştırma noktası
    vermek için kullanılır. Soru üretmez; soru görevi için boş çıktı döndürür.
    """

    def __init__(self, sentences=5, words_per_sentence=18):
        self.sentences = sentences
        self.words = words_per_sentence
        self.model_name = "ekstraktif-lead"
        self.adapter = None

    def generate(self, prompts):
        outputs = []
        for prompt in prompts:
            text = prompt.rsplit("Metin:\n", 1)[-1].split()
            if "sınav sorusu" in prompt:
                outputs.append("")
                continue
            # konuşma metninde nokta güvenilir olmadığı için sabit uzunlukta pencereler cümle sayılır
            pieces = [" ".join(text[i:i + self.words]) for i in range(0, len(text), self.words)]
            step = max(1, len(pieces) // self.sentences)
            outputs.append(" ".join(pieces[::step][:self.sentences]))
        return outputs

    def describe(self):
        return {"llm": self.model_name, "adaptor": None}
