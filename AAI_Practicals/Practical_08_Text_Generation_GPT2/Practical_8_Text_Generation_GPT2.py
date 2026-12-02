"""
PRACTICAL 8
Aim : Use Python libraries such as GPT-2 to TRAIN a generative model on a corpus
      of text data and generate new text based on the patterns it has learned.

What this program does:
  1. loads pre-trained GPT-2 (Transformer language model)
  2. generates text BEFORE training (baseline)
  3. fine-tunes GPT-2 on our own corpus  data/corpus_moral_stories.txt
     (16 short moral stories - "Once upon a time ... Moral: ...")
  4. reports perplexity before vs after training (lower = learned the corpus style)
  5. generates new stories AFTER training - they now follow the corpus pattern
     (Indian names, short fable, ends with "Moral: ...")
  6. saves the fine-tuned model in ./finetuned_model for later use

The journal code only generated text with the pre-trained model - it never
trained on any corpus, which is what the aim asks for.

Install : pip install torch transformers
Run     : python Practical_8_Text_Generation_GPT2.py                  (train + generate)
          python Practical_8_Text_Generation_GPT2.py --epochs 8 --model distilgpt2
          python Practical_8_Text_Generation_GPT2.py --generate_only --prompt "Once upon a time, a monkey"
          python Practical_8_Text_Generation_GPT2.py --corpus my_text.txt    (any .txt corpus)

Resources: data/corpus_moral_stories.txt (bundled).  The pre-trained GPT-2
           weights (~500 MB, distilgpt2 ~330 MB) download automatically from
           Hugging Face on the first run and are cached.
"""
import os
import math
import time
import argparse
import torch
from torch.utils.data import DataLoader, TensorDataset
from transformers import AutoModelForCausalLM, AutoTokenizer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CORPUS = os.path.join(BASE_DIR, "data", "corpus_moral_stories.txt")
SAVE_DIR = os.path.join(BASE_DIR, "finetuned_model")


def make_blocks(tokenizer, text, block_size):
    """Each story becomes one training sample, separated by the EOS token."""
    stories = [s.strip() for s in text.split("\n\n") if s.strip()]
    ids = []
    for s in stories:
        ids.extend(tokenizer.encode(s) + [tokenizer.eos_token_id])
    # chop the long token stream into equal blocks (language-model style)
    n_blocks = max(1, len(ids) // block_size)
    ids = ids[: n_blocks * block_size] if len(ids) >= block_size else ids
    blocks = torch.tensor(ids, dtype=torch.long).view(-1, min(block_size, len(ids)))
    return blocks, len(stories), len(ids)


@torch.no_grad()
def perplexity(model, blocks, batch_size=4):
    model.eval()
    total, n = 0.0, 0
    for i in range(0, len(blocks), batch_size):
        batch = blocks[i:i + batch_size]
        loss = model(input_ids=batch, labels=batch).loss
        total += loss.item() * len(batch)
        n += len(batch)
    return math.exp(total / n)


@torch.no_grad()
def generate(model, tokenizer, prompt, n=2, max_new_tokens=90, seed=42):
    model.eval()
    torch.manual_seed(seed)
    enc = tokenizer(prompt, return_tensors="pt")
    out = model.generate(**enc, do_sample=True, top_k=50, top_p=0.92, temperature=0.8,
                         max_new_tokens=max_new_tokens, no_repeat_ngram_size=3,
                         num_return_sequences=n, pad_token_id=tokenizer.eos_token_id)
    return [tokenizer.decode(o, skip_special_tokens=True).strip() for o in out]


def train(model, blocks, epochs, lr, batch_size):
    loader = DataLoader(TensorDataset(blocks), batch_size=batch_size, shuffle=True)
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)
    total_steps = epochs * len(loader)
    scheduler = torch.optim.lr_scheduler.LambdaLR(
        optimizer, lambda step: max(0.0, 1 - step / total_steps))      # linear decay
    for epoch in range(1, epochs + 1):
        model.train()
        start, losses = time.time(), []
        for (batch,) in loader:
            loss = model(input_ids=batch, labels=batch).loss
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step(); scheduler.step(); optimizer.zero_grad()
            losses.append(loss.item())
        avg = sum(losses) / len(losses)
        print(f"Epoch {epoch}/{epochs} | loss {avg:.4f} | perplexity {math.exp(avg):7.2f} "
              f"| {time.time() - start:.1f}s")


def print_samples(title, samples):
    print(f"\n{'=' * 20} {title} {'=' * 20}")
    for i, s in enumerate(samples, 1):
        print(f"[{i}] {s}\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="gpt2", help="gpt2 / distilgpt2 / gpt2-medium")
    parser.add_argument("--corpus", default=DEFAULT_CORPUS)
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--lr", type=float, default=5e-5)
    parser.add_argument("--batch_size", type=int, default=4)
    parser.add_argument("--block_size", type=int, default=128)
    parser.add_argument("--prompt", default="Once upon a time")
    parser.add_argument("--generate_only", action="store_true",
                        help="load ./finetuned_model and only generate")
    args = parser.parse_args()
    torch.manual_seed(42)

    if args.generate_only:
        tokenizer = AutoTokenizer.from_pretrained(SAVE_DIR)
        model = AutoModelForCausalLM.from_pretrained(SAVE_DIR)
        print_samples("Fine-tuned model", generate(model, tokenizer, args.prompt, n=3))
        return

    print(f"Loading pre-trained '{args.model}' ...")
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(args.model)

    text = open(args.corpus, encoding="utf-8").read()
    blocks, n_stories, n_tokens = make_blocks(tokenizer, text, args.block_size)
    print(f"Corpus: {os.path.basename(args.corpus)} | {n_stories} stories | "
          f"{n_tokens} tokens | {len(blocks)} training blocks of {blocks.shape[1]} tokens")

    ppl_before = perplexity(model, blocks)
    print_samples("BEFORE training (pre-trained GPT-2)", generate(model, tokenizer, args.prompt))

    print("Fine-tuning on the corpus ...")
    train(model, blocks, args.epochs, args.lr, args.batch_size)
    ppl_after = perplexity(model, blocks)

    print(f"\nPerplexity on corpus: before = {ppl_before:.2f}  ->  after = {ppl_after:.2f}")
    print_samples("AFTER training (fine-tuned GPT-2)", generate(model, tokenizer, args.prompt))
    print_samples("New prompt", generate(model, tokenizer, "Once upon a time, a young engineer", n=1))

    model.save_pretrained(SAVE_DIR)
    tokenizer.save_pretrained(SAVE_DIR)
    print(f"Fine-tuned model saved to: {SAVE_DIR}")


if __name__ == "__main__":
    main()
