# qwen3-4b üzerinde qlora eğitimi (gpu gerekir, 8 gb vram için ayarlandı)
# veri: eğitim = murat özalp (altın geliştirme videosu hariç), doğrulama = neü (farklı konuşmacı)
# girdi: ham / karma %10 / terim %50 görünümleri, hedef: öğretmenin ham görünümden ürettiği çıktı
# kayıp yalnızca hedef (asistan) jetonları üzerinden hesaplanır
# en iyi adaptör doğrulama kaybına göre seçilir; test konuşmacıları hiçbir aşamada kullanılmaz
# kesinti olursa aynı komut son checkpoint'ten devam eder
# çalıştırma: python kod/lora/egit.py --cikti modeller/lora/r16

import argparse
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "kod" / "uretim"))

from istemler import build_prompt  # noqa: E402
from llm import LLM_MODEL  # noqa: E402

DATA_DIR = ROOT / "veri" / "lora"


def build_examples(views):
    inputs = [json.loads(l) for l in (DATA_DIR / "girdiler.jsonl").read_text(encoding="utf-8").splitlines()]
    targets = {t["parca"]: t for t in (json.loads(l) for l in
               (DATA_DIR / "hedefler.jsonl").read_text(encoding="utf-8").splitlines())}
    examples = {"egitim": [], "dogrulama": []}
    for e in inputs:
        target = targets.get(e["parca"])
        if target is None or e["gorunum"] not in views:
            continue
        if target["ozet_gecerli"]:
            examples[e["kume"]].append((build_prompt("ozet", e["metin"]), target["ozet"]))
        if target["soru_gecerli"]:
            examples[e["kume"]].append((build_prompt("soru", e["metin"]), target["sorular"]))
    return examples


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cikti", default="modeller/lora/r16")
    parser.add_argument("--rank", type=int, default=16)
    parser.add_argument("--alpha", type=int, default=32)
    parser.add_argument("--epoch", type=float, default=3)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--birikim", type=int, default=16, help="gradient accumulation adımı")
    parser.add_argument("--max_uzunluk", type=int, default=1536)
    parser.add_argument("--gorunum", nargs="+", default=["ham", "karma", "terim"])
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    import torch
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from transformers import (AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, EarlyStoppingCallback,
                              Trainer, TrainingArguments)
    from transformers.trainer_utils import get_last_checkpoint

    random.seed(args.seed)
    torch.manual_seed(args.seed)
    tokenizer = AutoTokenizer.from_pretrained(LLM_MODEL)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    def encode(pair):
        prompt, answer = pair
        prefix = tokenizer.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False,
                                               add_generation_prompt=True, enable_thinking=False)
        prompt_ids = tokenizer(prefix, add_special_tokens=False)["input_ids"]
        answer_ids = tokenizer(answer + tokenizer.eos_token, add_special_tokens=False)["input_ids"]
        ids = (prompt_ids + answer_ids)[:args.max_uzunluk]
        labels = ([-100] * len(prompt_ids) + answer_ids)[:args.max_uzunluk]
        return {"input_ids": ids, "attention_mask": [1] * len(ids), "labels": labels}

    def collate(batch):
        width = max(len(b["input_ids"]) for b in batch)
        out = {k: [] for k in ("input_ids", "attention_mask", "labels")}
        for b in batch:
            pad = width - len(b["input_ids"])
            out["input_ids"].append(b["input_ids"] + [tokenizer.pad_token_id] * pad)
            out["attention_mask"].append(b["attention_mask"] + [0] * pad)
            out["labels"].append(b["labels"] + [-100] * pad)
        return {k: torch.tensor(v) for k, v in out.items()}

    examples = build_examples(set(args.gorunum))
    train = [encode(p) for p in examples["egitim"]]
    valid = [encode(p) for p in examples["dogrulama"]]
    random.shuffle(train)
    print(f"eğitim örneği: {len(train)}, doğrulama örneği: {len(valid)}")

    settings = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
                                  bnb_4bit_compute_dtype=torch.float16)
    model = AutoModelForCausalLM.from_pretrained(LLM_MODEL, quantization_config=settings, device_map="cuda")
    model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)
    model = get_peft_model(model, LoraConfig(
        r=args.rank, lora_alpha=args.alpha, lora_dropout=0.05, bias="none", task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
    model.print_trainable_parameters()

    output_dir = ROOT / args.cikti
    training = TrainingArguments(
        output_dir=str(output_dir), per_device_train_batch_size=1, per_device_eval_batch_size=1,
        gradient_accumulation_steps=args.birikim, num_train_epochs=args.epoch, learning_rate=args.lr,
        lr_scheduler_type="cosine", warmup_ratio=0.05, weight_decay=0.0, fp16=True, logging_steps=5,
        eval_strategy="steps", eval_steps=20, save_strategy="steps", save_steps=20, save_total_limit=3,
        load_best_model_at_end=True, metric_for_best_model="eval_loss", greater_is_better=False,
        gradient_checkpointing=True, optim="paged_adamw_8bit", report_to=[], seed=args.seed,
        remove_unused_columns=False)
    trainer = Trainer(model=model, args=training, train_dataset=train, eval_dataset=valid, data_collator=collate,
                      callbacks=[EarlyStoppingCallback(early_stopping_patience=3)])
    last = get_last_checkpoint(str(output_dir)) if output_dir.exists() else None
    trainer.train(resume_from_checkpoint=last)
    final = output_dir / "final"
    trainer.save_model(str(final))
    history = [h for h in trainer.state.log_history]
    (output_dir / "egitim_gecmisi.json").write_text(json.dumps({"args": vars(args), "gecmis": history,
                                                                "en_iyi": trainer.state.best_model_checkpoint},
                                                               ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"adaptör kaydedildi: {final}")


if __name__ == "__main__":
    main()
